from django.core.management.base import BaseCommand
from forum.models import ForumCategory

class Command(BaseCommand):
    help = 'Initialize default forum categories'

    def handle(self, *args, **options):
        categories = [
            {
                'name': 'General Discussion',
                'description': 'General discussions about Askira',
                'order': 1
            },
            {
                'name': 'Help & Support',
                'description': 'Get help with using Askira',
                'order': 2
            },
            {
                'name': 'Feature Requests',
                'description': 'Suggest new features for Askira',
                'order': 3
            },
            {
                'name': 'Bug Reports',
                'description': 'Report bugs and issues with Askira',
                'order': 4
            },
            {
                'name': 'Announcements',
                'description': 'Official announcements from the Askira team',
                'order': 5
            },
            {
                'name': "Join the Genie's Circle",
                'description': 'Community space for discussions and sharing ideas with fellow Askira users',
                'order': 6
            }
        ]

        created_count = 0
        existing_count = 0

        for category_data in categories:
            category, created = ForumCategory.objects.get_or_create(
                name=category_data['name'],
                defaults={
                    'description': category_data['description'],
                    'order': category_data['order']
                }
            )

            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'Created category: {category.name}'))
            else:
                existing_count += 1
                self.stdout.write(self.style.WARNING(f'Category already exists: {category.name}'))

        self.stdout.write(self.style.SUCCESS(
            f'Forum categories initialization complete. Created: {created_count}, Already existing: {existing_count}'
        ))
