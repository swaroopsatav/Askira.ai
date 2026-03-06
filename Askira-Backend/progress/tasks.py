# progress/tasks.py
from celery.loaders import app
from django.core.management import call_command

@app.task
def send_daily_reports():
    call_command('send_study_reports', frequency='daily')

from celery import shared_task
from django.core.management import call_command

@shared_task
def send_weekly_reports():
    call_command('send_study_reports', frequency='weekly')
