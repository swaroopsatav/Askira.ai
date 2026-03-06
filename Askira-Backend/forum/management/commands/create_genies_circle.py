from django.core.management.base import BaseCommand
from forum.create_genies_circle import create_genies_circle

class Command(BaseCommand):
    help = "Create the 'Join the Genie's Circle' forum category"

    def handle(self, *args, **options):
        category = create_genies_circle()
        self.stdout.write(self.style.SUCCESS(f"Operation completed for category: {category.name}"))