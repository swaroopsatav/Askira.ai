"""
Services for interacting with the Stripe API.
"""

import stripe
import time
import json
from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
import logging
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, retry_if_result
from functools import wraps
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# API keys will be initialized in each method to avoid module-level exposure
# stripe.api_version will be set in each method as well

# Define retry decorator for Stripe API calls with enhanced error handling
stripe_retry = retry(
    stop=stop_after_attempt(5),  # Retry up to 5 times for better reliability
    wait=wait_exponential(multiplier=1, min=2, max=30),  # Exponential backoff with longer max wait
    retry=retry_if_exception_type((
        stripe.error.APIConnectionError,  # Network issues
        stripe.error.RateLimitError,      # Rate limiting
        stripe.error.APIError,            # Generic API errors
        stripe.error.IdempotencyError,    # Idempotency key reuse
        stripe.error.InvalidRequestError  # Invalid request (only some cases should be retried)
    )),
    reraise=True,
    before_sleep=lambda retry_state: logger.warning(
        f"Retrying Stripe API call after error: {retry_state.outcome.exception()}, "
        f"attempt {retry_state.attempt_number}"
    )
)

# Define a function to determine if an InvalidRequestError should be retried
def should_retry_invalid_request(exception):
    if not isinstance(exception, stripe.error.InvalidRequestError):
        return False

    # Only retry specific error types that might be transient
    retriable_errors = [
        'rate_limit',
        'idempotency_key_in_use',
        'processing_error',
        'resource_missing',  # Resource might be created but not yet available
        'lock_timeout',
        'parameter_invalid_empty',  # Sometimes happens during high load
    ]

    # Check if error code is in retriable errors
    if hasattr(exception, 'code') and exception.code in retriable_errors:
        return True

    # Check error message for indications of transient issues
    error_message = str(exception).lower()
    transient_phrases = [
        'try again',
        'temporarily',
        'timeout',
        'currently unavailable',
        'please retry',
        'processing',
        'in progress'
    ]

    return any(phrase in error_message for phrase in transient_phrases)

# Enhanced retry decorator with idempotency key support and better error handling
def enhanced_stripe_retry(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Generate a unique idempotency key if not provided
        if 'idempotency_key' not in kwargs:
            # Create a key based on function name, args, and current timestamp
            key_base = f"{func.__name__}:{str(args)}:{str(sorted(kwargs.items()))}:{time.time()}"
            # Use a hash of the key_base to ensure it's not too long
            kwargs['idempotency_key'] = f"idempkey_{hash(key_base)}"

        max_retries = 5
        retry_count = 0
        last_exception = None

        while retry_count < max_retries:
            try:
                return func(*args, **kwargs)
            except stripe.error.CardError as e:
                # Card errors should not be retried as they're user-related
                logger.error(f"Card error in Stripe API call: {str(e)}")
                raise
            except stripe.error.InvalidRequestError as e:
                if should_retry_invalid_request(e):
                    retry_count += 1
                    wait_time = 2 ** retry_count  # Exponential backoff
                    logger.warning(f"Retrying Stripe API call after InvalidRequestError: {str(e)}, attempt {retry_count}")
                    time.sleep(wait_time)
                    last_exception = e
                    continue
                else:
                    logger.error(f"Non-retriable InvalidRequestError in Stripe API call: {str(e)}")
                    raise
            except (stripe.error.APIConnectionError,
                    stripe.error.RateLimitError,
                    stripe.error.APIError,
                    stripe.error.IdempotencyError) as e:
                retry_count += 1
                wait_time = 2 ** retry_count  # Exponential backoff
                logger.warning(f"Retrying Stripe API call after error: {str(e)}, attempt {retry_count}")
                time.sleep(wait_time)
                last_exception = e
                continue
            except Exception as e:
                # Log unexpected errors but don't retry
                logger.error(f"Unexpected error in Stripe API call: {str(e)}")
                raise

        # If we've exhausted retries, raise the last exception
        if last_exception:
            logger.error(f"Stripe API call failed after {max_retries} retries: {str(last_exception)}")
            raise last_exception

        # This should never happen, but just in case
        raise Exception("Stripe API call failed for unknown reason")

    return wrapper

class StripeService:
    """
    Service for interacting with the Stripe API.
    """

    @staticmethod
    @enhanced_stripe_retry
    def create_customer(user):
        """
        Create a Stripe customer for the given user and store the customer ID in the user model.
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            # Check if user already has a Stripe customer ID
            if user.stripe_customer_id:
                try:
                    # Try to retrieve the customer to verify it exists
                    customer = stripe.Customer.retrieve(user.stripe_customer_id)
                    logger.info(f"Using existing Stripe customer for user {user.id}: {customer.id}")
                    return customer
                except stripe.error.StripeError:
                    # If customer doesn't exist in Stripe, clear the stored ID and create a new one
                    user.stripe_customer_id = None
                    user.save(update_fields=['stripe_customer_id'])

            # Create a new customer
            customer = stripe.Customer.create(
                email=user.email,
                name=f"{user.first_name} {user.last_name}".strip() or user.username,
                metadata={
                    'user_id': user.id,
                    'username': user.username
                }
            )

            # Store the customer ID in the user model
            user.stripe_customer_id = customer.id
            user.save(update_fields=['stripe_customer_id'])

            logger.info(f"Created Stripe customer for user {user.id}: {customer.id}")
            return customer
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating customer: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def create_product(name, description=None, metadata=None):
        """
        Create a Stripe product.
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            product = stripe.Product.create(
                name=name,
                description=description,
                metadata=metadata or {}
            )
            logger.info(f"Created Stripe product: {product.id}")
            return product
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating product: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def create_price(product_id, unit_amount, currency=None, recurring=None, metadata=None):
        """
        Create a Stripe price for a product.
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            price = stripe.Price.create(
                product=product_id,
                unit_amount=int(unit_amount * 100),  # Convert to cents
                currency=currency or settings.STRIPE_CURRENCY,
                recurring=recurring,
                metadata=metadata or {}
            )
            logger.info(f"Created Stripe price: {price.id} for product {product_id}")
            return price
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating price: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def create_subscription(customer_id, price_id, trial_period_days=None, metadata=None, payment_behavior='default_incomplete',
                           payment_settings=None, expand=None):
        """
        Create a Stripe subscription for a customer with enhanced error handling.

        Args:
            customer_id: The Stripe customer ID
            price_id: The Stripe price ID
            trial_period_days: Optional trial period in days
            metadata: Additional metadata to store
            payment_behavior: How to handle the payment (default_incomplete, error_if_incomplete, etc.)
            payment_settings: Payment settings like payment_method_types, save_default_payment_method
            expand: List of fields to expand in the response

        Returns:
            The created Stripe subscription object
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            subscription_params = {
                'customer': customer_id,
                'items': [{'price': price_id}],
                'payment_behavior': payment_behavior,
                'metadata': metadata or {}
            }

            if trial_period_days is not None:
                subscription_params['trial_period_days'] = trial_period_days

            if payment_settings:
                subscription_params['payment_settings'] = payment_settings

            if expand:
                subscription_params['expand'] = expand

            # Add automatic tax if configured
            if hasattr(settings, 'STRIPE_AUTO_TAX_ENABLED') and settings.STRIPE_AUTO_TAX_ENABLED:
                subscription_params['automatic_tax'] = {'enabled': True}

            subscription = stripe.Subscription.create(**subscription_params)
            logger.info(f"Created Stripe subscription: {subscription.id} for customer {customer_id}")
            return subscription
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating subscription: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def cancel_subscription(subscription_id, cancel_at_period_end=True, cancellation_details=None):
        """
        Cancel a Stripe subscription with enhanced options.

        Args:
            subscription_id: The Stripe subscription ID
            cancel_at_period_end: Whether to cancel at period end or immediately
            cancellation_details: Optional details about the cancellation reason

        Returns:
            The updated Stripe subscription object
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            if cancel_at_period_end:
                params = {'cancel_at_period_end': True}

                # Add cancellation details if provided
                if cancellation_details:
                    params['cancellation_details'] = cancellation_details

                subscription = stripe.Subscription.modify(
                    subscription_id,
                    **params
                )
                logger.info(f"Marked Stripe subscription {subscription_id} for cancellation at period end")
            else:
                subscription = stripe.Subscription.delete(subscription_id)
                logger.info(f"Immediately canceled Stripe subscription {subscription_id}")

            return subscription
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error canceling subscription: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def update_subscription(subscription_id, price_id=None, metadata=None, proration_behavior=None,
                           proration_date=None, billing_cycle_anchor=None, trial_end=None,
                           cancel_at_period_end=None, payment_settings=None, items=None):
        """
        Update a Stripe subscription with enhanced options.

        Args:
            subscription_id: The Stripe subscription ID
            price_id: The new price ID (for plan changes)
            metadata: Additional metadata to store
            proration_behavior: How to handle proration (create_prorations, none, or always_invoice)
            proration_date: The timestamp to use for proration calculations
            billing_cycle_anchor: When to start the new billing cycle (now or unchanged)
            trial_end: When to end the trial period (timestamp or 'now')
            cancel_at_period_end: Whether to cancel at period end
            payment_settings: Payment settings like payment_method_types, save_default_payment_method
            items: Custom items array for complex subscription updates

        Returns:
            The updated Stripe subscription object
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            # First retrieve the subscription to get current state
            current_subscription = stripe.Subscription.retrieve(subscription_id)

            update_params = {}
            if metadata:
                update_params['metadata'] = metadata

            # Handle items/price update
            if items:
                # Use provided items array for complex updates
                update_params['items'] = items
            elif price_id:
                # Simple price update
                update_params['items'] = [
                    {
                        'id': current_subscription['items']['data'][0].id,
                        'price': price_id,
                    }
                ]

            # Handle proration settings for plan changes
            if proration_behavior:
                update_params['proration_behavior'] = proration_behavior

            if proration_date:
                update_params['proration_date'] = proration_date

            if billing_cycle_anchor:
                update_params['billing_cycle_anchor'] = billing_cycle_anchor

            if trial_end is not None:
                update_params['trial_end'] = trial_end

            if cancel_at_period_end is not None:
                update_params['cancel_at_period_end'] = cancel_at_period_end

            if payment_settings:
                update_params['payment_settings'] = payment_settings

            subscription = stripe.Subscription.modify(
                subscription_id,
                **update_params
            )

            logger.info(f"Updated Stripe subscription: {subscription_id}")
            if price_id:
                logger.info(f"Changed price to: {price_id} for subscription {subscription_id}")

            return subscription
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error updating subscription: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def create_checkout_session(price_id, customer_id=None, success_url=None, cancel_url=None, metadata=None,
                               trial_period_days=None, allow_promotion_codes=False, tax_id_collection=False, coupon_id=None):
        """
        Create a Stripe checkout session with enhanced options and security features.

        Args:
            price_id: The Stripe price ID
            customer_id: Optional Stripe customer ID
            success_url: URL to redirect to on success
            cancel_url: URL to redirect to on cancellation
            metadata: Additional metadata to store
            trial_period_days: Optional trial period in days
            allow_promotion_codes: Whether to allow promotion codes
            tax_id_collection: Whether to collect tax IDs
            coupon_id: Optional Stripe coupon ID to apply to the checkout session

        Returns:
            The created Stripe checkout session
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            session_params = {
                'payment_method_types': ['card', 'us_bank_account', 'link', 'cashapp', 'affirm', 'klarna'],
                'line_items': [
                    {
                        'price': price_id,
                        'quantity': 1,
                    },
                ],
                'mode': 'subscription',
                'success_url': success_url or settings.STRIPE_SUCCESS_URL,
                'cancel_url': cancel_url or settings.STRIPE_CANCEL_URL,
                'metadata': metadata or {},
                'allow_promotion_codes': allow_promotion_codes,
                # Enhanced security features
                'payment_intent_data': {
                    'setup_future_usage': 'off_session',
                    'capture_method': 'automatic',
                },
                # Collect customer's billing address for enhanced security
                'billing_address_collection': 'required',
                # Collect customer's email for better communication
                'customer_email': None if customer_id else metadata.get('user_email') if metadata else None,
                # Prevent customers from checking out with incomplete information
                'submit_type': 'pay',
                # Add client reference ID for better tracking
                'client_reference_id': metadata.get('user_id') if metadata else None,
            }

            if customer_id:
                session_params['customer'] = customer_id
                # Remove customer_email if customer_id is provided
                session_params.pop('customer_email', None)

            # Add subscription data
            subscription_data = {}

            if trial_period_days:
                subscription_data['trial_period_days'] = trial_period_days

            # Apply coupon if provided
            if coupon_id:
                subscription_data['coupon'] = coupon_id
                logger.info(f"Applying coupon {coupon_id} to checkout session")

            # Add subscription_data if we have any
            if subscription_data:
                session_params['subscription_data'] = subscription_data

            if tax_id_collection:
                session_params['tax_id_collection'] = {'enabled': True}

            # Add automatic tax if configured
            if hasattr(settings, 'STRIPE_AUTO_TAX_ENABLED') and settings.STRIPE_AUTO_TAX_ENABLED:
                session_params['automatic_tax'] = {'enabled': True}

            # Add consent collection for terms of service and privacy policy
            session_params['consent_collection'] = {
                'terms_of_service': 'required',
            }

            # Remove None values to avoid Stripe API errors
            session_params = {k: v for k, v in session_params.items() if v is not None}

            checkout_session = stripe.checkout.Session.create(**session_params)
            logger.info(f"Created Stripe checkout session: {checkout_session.id}")
            return checkout_session
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating checkout session: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def create_coupon(percent_off=None, amount_off=None, duration='once', duration_in_months=None, name=None, metadata=None):
        """
        Create a Stripe coupon.
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            coupon_params = {
                'duration': duration,
                'metadata': metadata or {}
            }

            if percent_off:
                coupon_params['percent_off'] = percent_off
            elif amount_off:
                coupon_params['amount_off'] = int(amount_off * 100)  # Convert to cents
                coupon_params['currency'] = settings.STRIPE_CURRENCY

            if duration == 'repeating' and duration_in_months:
                coupon_params['duration_in_months'] = duration_in_months

            if name:
                coupon_params['name'] = name

            coupon = stripe.Coupon.create(**coupon_params)
            logger.info(f"Created Stripe coupon: {coupon.id}")
            return coupon
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating coupon: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def handle_webhook_event(payload, sig_header):
        """
        Handle a Stripe webhook event.
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
            logger.info(f"Received Stripe webhook event: {event.type} with ID: {event.id}")
            return event
        except ValueError as e:
            # Invalid payload
            logger.error(f"Invalid Stripe webhook payload: {str(e)}")
            raise
        except stripe.error.SignatureVerificationError as e:
            # Invalid signature
            logger.error(f"Invalid Stripe webhook signature: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def retry_payment_intent(payment_intent_id, payment_method=None):
        """
        Retry a failed payment intent.

        Args:
            payment_intent_id: The Stripe payment intent ID
            payment_method: Optional new payment method to use

        Returns:
            The updated payment intent
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            params = {'payment_method': payment_method} if payment_method else {}

            # Confirm the payment intent to retry it
            payment_intent = stripe.PaymentIntent.confirm(
                payment_intent_id,
                **params
            )

            logger.info(f"Retried payment for intent: {payment_intent_id}")
            return payment_intent
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error retrying payment intent: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def retry_invoice_payment(invoice_id, payment_method=None):
        """
        Retry payment for a failed invoice.

        Args:
            invoice_id: The Stripe invoice ID
            payment_method: Optional new payment method to use

        Returns:
            The updated invoice
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            params = {}
            if payment_method:
                params['payment_method'] = payment_method

            invoice = stripe.Invoice.pay(
                invoice_id,
                **params
            )

            logger.info(f"Retried payment for invoice: {invoice_id}")
            return invoice
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error retrying invoice payment: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def update_default_payment_method(customer_id, payment_method_id):
        """
        Update the default payment method for a customer.

        Args:
            customer_id: The Stripe customer ID
            payment_method_id: The Stripe payment method ID

        Returns:
            The updated customer
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            # First attach the payment method to the customer
            stripe.PaymentMethod.attach(
                payment_method_id,
                customer=customer_id
            )

            # Then set it as the default payment method
            customer = stripe.Customer.modify(
                customer_id,
                invoice_settings={
                    'default_payment_method': payment_method_id
                }
            )

            logger.info(f"Updated default payment method to {payment_method_id} for customer {customer_id}")
            return customer
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error updating default payment method: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def get_payment_methods(customer_id, type='card'):
        """
        Get payment methods for a customer.

        Args:
            customer_id: The Stripe customer ID
            type: The payment method type (card, sepa_debit, etc.)

        Returns:
            List of payment methods
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            payment_methods = stripe.PaymentMethod.list(
                customer=customer_id,
                type=type
            )

            return payment_methods.data
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error getting payment methods: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def update_plan_price(product_id, new_price, currency=None, recurring=None, metadata=None):
        """
        Update a plan's price by creating a new Stripe price.

        Since Stripe doesn't allow updating existing prices, this method creates a new price
        and returns the new price ID. The old price remains in Stripe but can be archived.

        Args:
            product_id: The Stripe product ID associated with the plan
            new_price: The new price amount
            currency: The currency (defaults to settings.STRIPE_CURRENCY)
            recurring: The recurring parameters (interval, interval_count, etc.)
            metadata: Additional metadata to store

        Returns:
            The new Stripe price object
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            # Create a new price for the product
            price = stripe.Price.create(
                product=product_id,
                unit_amount=int(new_price * 100),  # Convert to cents
                currency=currency or settings.STRIPE_CURRENCY,
                recurring=recurring,
                metadata=metadata or {}
            )

            logger.info(f"Created new Stripe price: {price.id} for product {product_id} with amount {new_price}")
            return price
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating new price: {str(e)}")
            raise

    @staticmethod
    @enhanced_stripe_retry
    def update_subscription_amount(subscription_id, custom_amount):
        """
        Update a subscription with a custom amount.

        This method uses Stripe's subscription update API to apply a custom amount
        by creating a custom price and updating the subscription.

        Args:
            subscription_id: The Stripe subscription ID
            custom_amount: The custom amount to charge (in dollars)

        Returns:
            The updated Stripe subscription object
        """
        # Initialize Stripe API key and version for this method call
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.api_version = settings.STRIPE_API_VERSION

        try:
            # First retrieve the subscription to get current state
            current_subscription = stripe.Subscription.retrieve(
                subscription_id,
                expand=['items.data.price.product']
            )

            # Get the current subscription item
            subscription_item = current_subscription['items']['data'][0]
            product_id = subscription_item.price.product.id

            # Create a new custom price for the product
            custom_price = stripe.Price.create(
                product=product_id,
                unit_amount=int(custom_amount * 100),  # Convert to cents
                currency=settings.STRIPE_CURRENCY,
                recurring={
                    'interval': subscription_item.price.recurring.interval,
                    'interval_count': subscription_item.price.recurring.interval_count
                },
                metadata={
                    'custom_price': 'true',
                    'original_price_id': subscription_item.price.id
                }
            )

            # Update the subscription with the new price
            updated_subscription = stripe.Subscription.modify(
                subscription_id,
                items=[{
                    'id': subscription_item.id,
                    'price': custom_price.id,
                }],
                proration_behavior='none'  # Don't prorate the price change
            )

            logger.info(f"Updated subscription {subscription_id} with custom amount {custom_amount}")
            return updated_subscription
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error updating subscription amount: {str(e)}")
            raise