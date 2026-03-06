from django.db import models
from django.utils.text import slugify
from forum.models import ForumCategory

def create_genies_circle():
    """
    Create the 'Join the Genie's Circle' forum category if it doesn't exist.
    """
    category_data = {
        'name': "Join the Genie's Circle",
        'description': 'Community space for discussions and sharing ideas with fellow Askira users',
        'order': 6
    }
    
    category, created = ForumCategory.objects.get_or_create(
        name=category_data['name'],
        defaults={
            'description': category_data['description'],
            'order': category_data['order']
        }
    )
    
    if created:
        print(f"Created category: {category.name}")
    else:
        print(f"Category already exists: {category.name}")
    
    return category

if __name__ == "__main__":
    # This will only run when the script is executed directly
    create_genies_circle()