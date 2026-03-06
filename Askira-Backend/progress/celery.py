from celery.loaders import app
from celery.schedules import crontab

app.conf.beat_schedule = {
    'send-daily-study-reports': {
        'task': 'progress.tasks.send_daily_reports',
        'schedule': crontab(hour=7, minute=0),  # Every day at 7:00 AM
    },
}

from celery.schedules import crontab

app.conf.beat_schedule = {
    'send-weekly-study-reports': {
        'task': 'progress.tasks.send_weekly_reports',
        'schedule': crontab(hour=7, minute=0, day_of_week=1),  # Monday at 7 AM
    },
}
