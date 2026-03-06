#!/usr/bin/env python
"""
Test script for data retention policies.

This script runs the apply_data_retention management command with the --dry-run option
to test if it correctly identifies student data that should be deleted or anonymized
according to the retention policies.
"""

import os
import sys
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.settings.dev')
django.setup()

from django.core.management import call_command
from django.utils import timezone
from datetime import timedelta

from users.models import User
from progress.models import StudySession, StudyChallenge, Report
from gemini_chat.models import ChatSession

def main():
    """Run the test for data retention policies."""
    print("Testing data retention policies...")
    
    # Count records before running the command
    print("\nCurrent record counts:")
    print(f"Study Sessions: {StudySession.objects.count()}")
    print(f"Study Challenges: {StudyChallenge.objects.count()}")
    print(f"Study Reports: {Report.objects.count()}")
    print(f"Chat Sessions: {ChatSession.objects.count()}")
    
    # Run the command with --dry-run option
    print("\nRunning apply_data_retention command with --dry-run option...")
    call_command('apply_data_retention', '--dry-run')
    
    print("\nTest completed. Check the output above to see what data would be deleted or anonymized.")
    print("No actual changes were made to the database.")

if __name__ == '__main__':
    main()