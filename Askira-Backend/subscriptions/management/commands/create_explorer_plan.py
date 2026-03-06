from django.core.management.base import BaseCommand
from subscriptions.models import Plan
from django.utils.text import slugify

class Command(BaseCommand):
    help = 'Creates or updates the Explorer plan with 20 chats/day, progress tracking, and email support.'

    def handle(self, *args, **options):
        # Check if the Explorer plan already exists
        explorer_plan, created = Plan.objects.get_or_create(
            slug='explorer',
            defaults={
                'name': 'Explorer',
                'price': 4.99,
                'billing_cycle': 'monthly',
                'description': 'Explorer plan with 20 AI chats per day, progress tracking, and email support.',
                'features': {
                    'chat_access': True,
                    'daily_chat_limit': 20,
                    'progress_tracking': True,
                    'email_support': True,
                },
                'is_active': True,
                'is_best_value': False,
                'chat_messages_limit': 20,
                'chat_limit_type': 'daily',
                'user_type': 'all',
            }
        )

        if created:
            self.stdout.write(self.style.SUCCESS('Successfully created Explorer plan'))
        else:
            # Update the existing plan
            explorer_plan.name = 'Explorer'
            explorer_plan.price = 4.99
            explorer_plan.description = 'Explorer plan with 20 AI chats per day, progress tracking, and email support.'
            explorer_plan.features = {
                'chat_access': True,
                'daily_chat_limit': 20,
                'progress_tracking': True,
                'email_support': True,
            }
            explorer_plan.is_active = True
            explorer_plan.chat_messages_limit = 20
            explorer_plan.chat_limit_type = 'daily'
            explorer_plan.user_type = 'all'
            explorer_plan.save()
            self.stdout.write(self.style.SUCCESS('Successfully updated Explorer plan'))