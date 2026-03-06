from django.db.models import Count, Q, Sum
from django.utils import timezone
from datetime import timedelta
from .models import Thread, Reply, ThreadLike, ReplyLike, Report

def get_forum_activity_analytics(days=30):
    """
    Get forum activity analytics for the specified number of days
    """
    end_date = timezone.now()
    start_date = end_date - timedelta(days=days)

    # Thread statistics
    threads_count = Thread.objects.filter(created_at__gte=start_date).count()
    threads_by_category = Thread.objects.filter(created_at__gte=start_date).values('category__name').annotate(count=Count('id'))

    # Reply statistics
    replies_count = Reply.objects.filter(created_at__gte=start_date).count()

    # Engagement statistics
    thread_likes_count = ThreadLike.objects.filter(created_at__gte=start_date).count()
    reply_likes_count = ReplyLike.objects.filter(created_at__gte=start_date).count()
    total_likes = thread_likes_count + reply_likes_count

    # View statistics
    total_views = Thread.objects.filter(created_at__gte=start_date).aggregate(total_views=Sum('views_count'))['total_views'] or 0

    # Moderation statistics
    reports_count = Report.objects.filter(created_at__gte=start_date).count()
    resolved_reports_count = Report.objects.filter(
        created_at__gte=start_date,
        status__in=['resolved', 'dismissed']
    ).count()

    # Most active threads
    most_active_threads = Thread.objects.filter(created_at__gte=start_date).annotate(
        replies_count=Count('replies')
    ).order_by('-replies_count')[:5]

    # Most viewed threads
    most_viewed_threads = Thread.objects.filter(created_at__gte=start_date).order_by('-views_count')[:5]

    # Most liked threads
    most_liked_threads = Thread.objects.filter(created_at__gte=start_date).annotate(
        likes_count=Count('likes')
    ).order_by('-likes_count')[:5]

    return {
        'period_days': days,
        'start_date': start_date,
        'end_date': end_date,
        'threads_count': threads_count,
        'threads_by_category': list(threads_by_category),
        'replies_count': replies_count,
        'total_likes': total_likes,
        'thread_likes_count': thread_likes_count,
        'reply_likes_count': reply_likes_count,
        'total_views': total_views,
        'reports_count': reports_count,
        'resolved_reports_count': resolved_reports_count,
        'most_active_threads': [
            {
                'id': thread.id,
                'title': thread.title,
                'replies_count': thread.replies_count,
                'author': thread.author.username,
                'created_at': thread.created_at
            } for thread in most_active_threads
        ],
        'most_viewed_threads': [
            {
                'id': thread.id,
                'title': thread.title,
                'views_count': thread.views_count,
                'author': thread.author.username,
                'created_at': thread.created_at
            } for thread in most_viewed_threads
        ],
        'most_liked_threads': [
            {
                'id': thread.id,
                'title': thread.title,
                'likes_count': thread.likes_count,
                'author': thread.author.username,
                'created_at': thread.created_at
            } for thread in most_liked_threads
        ]
    }