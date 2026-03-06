from django.contrib import admin
from .models import Plan, Coupon, Subscription, Payment
from .analytics import SubscriptionEvent

@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'billing_cycle')
    search_fields = ('name',)

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_type', 'discount_value', 'valid_from', 'valid_until', 'is_active', 'times_used', 'max_uses')
    list_filter = ('is_active', 'discount_type')
    search_fields = ('code',)
    readonly_fields = ('times_used',)
    fieldsets = (
        (None, {
            'fields': ('code', 'discount_type', 'discount_value', 'is_active')
        }),
        ('Stripe', {
            'fields': ('stripe_coupon_id',),
            'classes': ('collapse',),
        }),
        ('Validity', {
            'fields': ('valid_from', 'valid_until', 'max_uses', 'times_used')
        }),
    )

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'start_date', 'end_date', 'is_active')
    list_filter = ('plan', 'status')
    search_fields = ('user__username',)
    readonly_fields = ('chat_messages_used', 'created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': ('user', 'plan', 'status', 'coupon')
        }),
        ('Stripe', {
            'fields': ('stripe_subscription_id',),
            'classes': ('collapse',),
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date', 'trial_end', 'current_period_start', 'current_period_end')
        }),
        ('Cancellation', {
            'fields': ('cancel_at_period_end', 'canceled_at')
        }),
        ('Usage', {
            'fields': ('chat_messages_used',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'amount', 'currency', 'status', 'created_at')
    list_filter = ('status', 'currency')
    search_fields = ('user__username', 'user__email', 'stripe_payment_intent_id', 'stripe_charge_id')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': ('id', 'user', 'subscription', 'amount', 'currency', 'status', 'payment_method')
        }),
        ('Stripe', {
            'fields': ('stripe_payment_intent_id', 'stripe_charge_id', 'receipt_url'),
            'classes': ('collapse',),
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

@admin.register(SubscriptionEvent)
class SubscriptionEventAdmin(admin.ModelAdmin):
    list_display = ('user', 'event_type', 'subscription', 'previous_plan', 'new_plan', 'created_at')
    list_filter = ('event_type', 'created_at')
    search_fields = ('user__username', 'user__email', 'subscription__stripe_subscription_id')
    readonly_fields = ('created_at',)
    fieldsets = (
        (None, {
            'fields': ('user', 'subscription', 'event_type')
        }),
        ('Plan Changes', {
            'fields': ('previous_plan', 'new_plan', 'previous_status', 'new_status')
        }),
        ('Additional Data', {
            'fields': ('metadata', 'created_at')
        }),
    )