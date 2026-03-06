from django.core.management.base import BaseCommand
from subscriptions.models import Plan
from django.utils.text import slugify

class Command(BaseCommand):
    help = 'Creates or updates the MasterMind plan with unlimited AI chats, personalized weekly plans, and custom focus training.'

    def handle(self, *args, **options):
        # Check if the MasterMind plan already exists
        mastermind_plan, created = Plan.objects.get_or_create(
            slug='mastermind',
            defaults={
                'name': 'MasterMind',
                'price': 9.99,
                'billing_cycle': 'monthly',
                'description': 'MasterMind plan with unlimited AI chats, personalized weekly plans, and custom focus training.',
                'features': {
                    'chat_access': True,
                    'unlimited_chats': True,
                    'personalized_weekly_plans': True,
                    'custom_focus_training': True,
                },
                'is_active': True,
                'is_best_value': True,
                'chat_messages_limit': 0,  # 0 or None for unlimited
                'chat_limit_type': 'total',
                'user_type': 'all',
            }
        )

        if created:
            self.stdout.write(self.style.SUCCESS('Successfully created MasterMind plan'))
        else:
            # Update the existing plan
            mastermind_plan.name = 'MasterMind'
            mastermind_plan.price = 9.99
            mastermind_plan.description = 'MasterMind plan with unlimited AI chats, personalized weekly plans, and custom focus training.'
            mastermind_plan.features = {
                'chat_access': True,
                'unlimited_chats': True,
                'personalized_weekly_plans': True,
                'custom_focus_training': True,
            }
            mastermind_plan.is_active = True
            mastermind_plan.is_best_value = True
            mastermind_plan.chat_messages_limit = 0  # 0 or None for unlimited
            mastermind_plan.chat_limit_type = 'total'
            mastermind_plan.user_type = 'all'
            mastermind_plan.save()
            self.stdout.write(self.style.SUCCESS('Successfully updated MasterMind plan')) 