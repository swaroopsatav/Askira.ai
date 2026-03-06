"""
Management command to initialize subscription plans in the database and Stripe.
"""

import json
from django.core.management.base import BaseCommand
from django.conf import settings
from subscriptions.models import Plan
from subscriptions.services import StripeService
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Initialize subscription plans in the database and Stripe'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force recreation of plans even if they already exist',
        )

    def handle(self, *args, **options):
        force = options['force']

        if not hasattr(settings, 'SUBSCRIPTION_PLANS'):
            self.stdout.write(self.style.ERROR('SUBSCRIPTION_PLANS setting is not defined'))
            return

        for slug, plan_data in settings.SUBSCRIPTION_PLANS.items():
            self.create_or_update_plan(slug, plan_data, force)

        self.stdout.write(self.style.SUCCESS('Successfully initialized subscription plans'))

    def create_or_update_plan(self, slug, plan_data, force):
        """Create or update a subscription plan in the database and Stripe."""
        try:
            # Check if plan already exists
            try:
                plan = Plan.objects.get(slug=slug)
                if not force:
                    self.stdout.write(f"Plan '{slug}' already exists, skipping...")
                    return
                self.stdout.write(f"Updating existing plan '{slug}'...")
            except Plan.DoesNotExist:
                plan = Plan(slug=slug)
                self.stdout.write(f"Creating new plan '{slug}'...")

            # Update plan fields from settings
            plan.name = plan_data.get('name', slug.title())
            plan.price = plan_data.get('price', 0)
            plan.billing_cycle = plan_data.get('billing_cycle', 'monthly')
            plan.description = plan_data.get('description', '')
            plan.features = plan_data.get('features', {})
            plan.is_active = plan_data.get('is_active', True)
            plan.is_best_value = plan_data.get('is_best_value', False)
            plan.chat_messages_limit = plan_data.get('chat_messages_limit', 100)
            plan.chat_limit_type = plan_data.get('chat_limit_type', 'total')
            plan.user_type = plan_data.get('user_type', 'all')

            # Create or update Stripe product and price if not a free plan
            if plan.price > 0 and getattr(settings, 'STRIPE_SECRET_KEY', None):
                try:
                    # Create or get Stripe product
                    if not plan.stripe_price_id or force:
                        # Create product in Stripe
                        product = StripeService.create_product(
                            name=plan.name,
                            description=plan.description,
                            metadata={'plan_slug': slug}
                        )
                        # Create price in Stripe
                        recurring = {
                            'interval': 'month' if plan.billing_cycle == 'monthly' else 'year',
                        }
                        price = StripeService.create_price(
                            product_id=product.id,
                            unit_amount=plan.price,
                            recurring=recurring,
                            metadata={'plan_slug': slug}
                        )
                        plan.stripe_price_id = price.id
                        self.stdout.write(f"Created Stripe product and price for '{slug}'")
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"Error creating Stripe product/price for '{slug}': {str(e)}"))

            # Save plan to database
            plan.save()
            self.stdout.write(self.style.SUCCESS(f"Successfully saved plan '{slug}'"))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error creating/updating plan '{slug}': {str(e)}"))