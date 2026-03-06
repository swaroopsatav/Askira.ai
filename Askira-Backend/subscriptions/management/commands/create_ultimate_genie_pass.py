from django.core.management.base import BaseCommand
from subscriptions.models import Plan
from django.utils.text import slugify

class Command(BaseCommand):
    help = 'Creates or updates the Ultimate Genie Pass plan with all features, early access to new features, and a digital certificate of progress.'

    def handle(self, *args, **options):
        # Check if the Ultimate Genie Pass plan already exists
        genie_plan, created = Plan.objects.get_or_create(
            slug='ultimate-genie-pass',
            defaults={
                'name': 'Ultimate Genie Pass',
                'price': 99.00,
                'billing_cycle': 'yearly',
                'description': 'Ultimate Genie Pass: All features, early access to new features, and a digital certificate of progress.',
                'features': {
                    'chat_access': True,
                    'unlimited_chats': True,
                    'personalized_weekly_plans': True,
                    'custom_focus_training': True,
                    'progress_tracking': True,
                    'email_support': True,
                    'weekly_challenge': True,
                    'journaling_prompts': True,
                    'early_access': True,
                    'digital_certificate': True,
                },
                'is_active': True,
                'is_best_value': True,
                'chat_messages_limit': 0,  # 0 or None for unlimited
                'chat_limit_type': 'total',
                'user_type': 'all',
            }
        )

        if created:
            self.stdout.write(self.style.SUCCESS('Successfully created Ultimate Genie Pass plan'))
        else:
            # Update the existing plan
            genie_plan.name = 'Ultimate Genie Pass'
            genie_plan.price = 99.00
            genie_plan.billing_cycle = 'yearly'
            genie_plan.description = 'Ultimate Genie Pass: All features, early access to new features, and a digital certificate of progress.'
            genie_plan.features = {
                'chat_access': True,
                'unlimited_chats': True,
                'personalized_weekly_plans': True,
                'custom_focus_training': True,
                'progress_tracking': True,
                'email_support': True,
                'weekly_challenge': True,
                'journaling_prompts': True,
                'early_access': True,
                'digital_certificate': True,
            }
            genie_plan.is_active = True
            genie_plan.is_best_value = True
            genie_plan.chat_messages_limit = 0  # 0 or None for unlimited
            genie_plan.chat_limit_type = 'total'
            genie_plan.user_type = 'all'
            genie_plan.save()
            self.stdout.write(self.style.SUCCESS('Successfully updated Ultimate Genie Pass plan')) 