from django.core.management.base import BaseCommand
from subscriptions.models import Plan
from django.utils.text import slugify

class Command(BaseCommand):
    help = 'Creates or updates the Starter (Free) plan with 5 chats/day limit'

    def handle(self, *args, **options):
        # Check if the free plan already exists
        free_plan, created = Plan.objects.get_or_create(
            slug='starter-free',
            defaults={
                'name': 'Starter (Free)',
                'price': 0,
                'billing_cycle': 'monthly',
                'description': 'Free plan with 5 chats per day',
                'features': {
                    'chat_access': True,
                    'daily_chat_limit': 5,
                    'weekly_challenge': True,
                    'journaling_prompts': True,
                },
                'is_active': True,
                'is_best_value': False,
                'chat_messages_limit': 5,
                'chat_limit_type': 'daily',
                'user_type': 'all',
            }
        )

        if created:
            self.stdout.write(self.style.SUCCESS('Successfully created Starter (Free) plan'))
        else:
            # Update the existing plan
            free_plan.name = 'Starter (Free)'
            free_plan.price = 0
            free_plan.description = 'Free plan with 5 chats per day'
            free_plan.features = {
                'chat_access': True,
                'daily_chat_limit': 5,
                'weekly_challenge': True,
                'journaling_prompts': True,
            }
            free_plan.is_active = True
            free_plan.chat_messages_limit = 5
            free_plan.chat_limit_type = 'daily'
            free_plan.user_type = 'all'
            free_plan.save()
            
            self.stdout.write(self.style.SUCCESS('Successfully updated Starter (Free) plan'))