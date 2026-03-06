"""
Script to add the Explorer plan to the database.
Run this script with Django's shell:
python manage.py shell < add_explorer_plan.py
"""

from subscriptions.models import Plan

# Check if the Explorer plan already exists
explorer_plan, created = Plan.objects.get_or_create(
    slug='explorer',
    defaults={
        'name': 'Explorer',
        'price': 4.99,
        'billing_cycle': 'monthly',
        'description': 'Affordable plan with 20 chats per day and progress tracking',
        'features': {
            'chat_access': True,
            'daily_chat_limit': 20,
            'progress_tracking': True,
        },
        'is_active': True,
        'is_best_value': False,
        'chat_messages_limit': 20,
        'chat_limit_type': 'daily',
        'user_type': 'student',
    }
)

if created:
    print('Successfully created Explorer plan')
else:
    # Update the existing plan
    explorer_plan.name = 'Explorer'
    explorer_plan.price = 4.99
    explorer_plan.description = 'Affordable plan with 20 chats per day and progress tracking'
    explorer_plan.features = {
        'chat_access': True,
        'daily_chat_limit': 20,
        'progress_tracking': True,
    }
    explorer_plan.is_active = True
    explorer_plan.chat_messages_limit = 20
    explorer_plan.chat_limit_type = 'daily'
    explorer_plan.user_type = 'student'
    explorer_plan.save()
    
    print('Successfully updated Explorer plan')