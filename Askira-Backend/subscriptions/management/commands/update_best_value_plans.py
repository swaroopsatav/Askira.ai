"""
Management command to update the 'is_best_value' flag for all subscription plans.
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from subscriptions.models import Plan

class Command(BaseCommand):
    help = 'Update the "Best Value" flag for all subscription plans'

    def handle(self, *args, **options):
        self.stdout.write('Updating "Best Value" flags for subscription plans...')
        
        with transaction.atomic():
            # Reset all is_best_value flags first
            Plan.objects.filter(is_active=True).update(is_best_value=False)
            
            # Process each combination of user_type and billing_cycle
            user_types = ['all', 'student']
            billing_cycles = ['monthly', 'yearly']
            
            for ut in user_types:
                for bc in billing_cycles:
                    # Get plans for this combination
                    plans = Plan.objects.filter(
                        is_active=True,
                        user_type__in=[ut, 'all'],
                        billing_cycle=bc
                    )
                    
                    # Calculate best value
                    best_value_plan = None
                    best_value_score = float('inf')
                    
                    for plan in plans:
                        # Calculate monthly equivalent price
                        monthly_price = plan.price / 12 if bc == 'yearly' else plan.price
                        
                        # Calculate value score (lower is better)
                        feature_count = len(plan.features)
                        if feature_count == 0:
                            feature_count = 1  # Avoid division by zero
                        
                        value_score = monthly_price / feature_count
                        
                        # Update best value plan if this one is better
                        if value_score < best_value_score:
                            best_value_score = value_score
                            best_value_plan = plan
                    
                    # Mark the best value plan
                    if best_value_plan:
                        best_value_plan.is_best_value = True
                        best_value_plan.save()
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'Marked "{best_value_plan.name}" as "Best Value" for user_type="{ut}", billing_cycle="{bc}"'
                            )
                        )
        
        self.stdout.write(self.style.SUCCESS('Successfully updated "Best Value" flags for all subscription plans'))