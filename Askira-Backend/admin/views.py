from users.models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .serializers import AdminUserSerializer, StaticPageSerializer
from .permissions import IsAdminUser
from .filters import AdminUserFilter
from users.throttles import AdminRateThrottle
from django_filters.rest_framework import DjangoFilterBackend
# from chats.models import ChatSession as RegularChatSession, ChatMessage
from django.db.models import Count, Sum, F, Q, Case, When, IntegerField
from django.utils import timezone
from datetime import timedelta
from subscriptions.models import Subscription, Payment, Plan
from subscriptions.analytics import get_subscription_metrics
from .models import StaticPage
from forum.models import Thread, Reply, Report, UserWarning, UserSuspension, UserBan
from forum.moderation import ModerationAction
from django.db.models.functions import TruncDay, TruncWeek, TruncMonth
from django.db import transaction
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status


class AdminLoginAPIView(APIView):
    permission_classes = [AllowAny]

    ADMIN_USERNAME = "Pravin"
    ADMIN_PASSWORD = "Pass@1234"

    def post(self, request, *args, **kwargs):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response({"detail": "Username and password are required."}, status=400)

        if username != self.ADMIN_USERNAME or password != self.ADMIN_PASSWORD:
            return Response({"detail": "Access denied. Not authorized."}, status=403)

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:
            refresh = RefreshToken.for_user(user)
            return Response({
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "username": user.username,
                "is_staff": user.is_staff,
                "status" : "success",
                "role" : "admin",
            }, status=200)
        else:
            return Response({"detail": "Invalid credentials or not an admin."}, status=401)


class AdminUserAPIView(APIView):
    """
    APIView for managing admin users.

    Filtering:
    - Use query parameters to filter users (e.g., ?is_active=true&username=john)

    Searching:
    - Use ?search=term to search in username and nickname

    Ordering:
    - Use ?ordering=field to order results (prefix with - for descending order) 
    - Example: ?ordering=-created_at for newest users first

    Throttling:
    - Admin operations are throttled to prevent abuse
    - Admin users have higher rate limits
    """
    permission_classes = [IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    # Set your fixed admin credentials here
    ADMIN_USERNAME = "adminuser"
    ADMIN_PASSWORD = "adminpass"

    def post(self, request,  *args, **kwargs):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response({"detail": "Username and password are required."}, status=status.HTTP_400_BAD_REQUEST)

        # Only allow one specific admin to log in
        if username != self.ADMIN_USERNAME or password != self.ADMIN_PASSWORD:
            return Response({"detail": "Access denied. Not authorized."}, status=status.HTTP_403_FORBIDDEN)

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:
            refresh = RefreshToken.for_user(user)
            return Response({
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "username": user.username,
                "is_staff": user.is_staff,
            }, status=status.HTTP_200_OK)
        else:
            return Response({"detail": "Invalid credentials or not an admin."}, status=status.HTTP_401_UNAUTHORIZED)


    def get(self, request, *args, **kwargs):
        try:
            queryset = User.objects.all()

            # Apply filters
            filter_backend = DjangoFilterBackend()
            filterset = AdminUserFilter(request.GET, queryset=queryset)
            if filterset.is_valid():
                queryset = filterset.qs

            # Apply search
            search_term = request.GET.get('search', None)
            if search_term:
                queryset = queryset.filter(username__icontains=search_term) | queryset.filter(
                    nickname__icontains=search_term)

            # Apply ordering
            ordering = request.GET.get('ordering', '-created_at')
            queryset = queryset.order_by(ordering)

            serializer = AdminUserSerializer(queryset, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

    def post(self, request, *args, **kwargs):
        try:
            serializer = AdminUserSerializer(data=request.data)
            if serializer.is_valid():
                with transaction.atomic():
                    serializer.save()
                return Response(serializer.data, status=201)
            return Response(serializer.errors, status=400)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

    def put(self, request, *args, **kwargs):
        try:
            user = User.objects.get(id=kwargs.get('pk'))
            serializer = AdminUserSerializer(user, data=request.data, partial=True)
            if serializer.is_valid():
                with transaction.atomic():
                    serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=400)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

    def delete(self, request, *args, **kwargs):
        try:
            user = User.objects.get(id=kwargs.get('pk'))
            with transaction.atomic():
                user.delete()
            return Response(status=204)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)
        except Exception as e:
            return Response({"error": str(e)}, status=400)


class DeleteUserAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def delete(self, request, *args, **kwargs):
        try:
            user = User.objects.get(id=kwargs.get('pk'))
            with transaction.atomic():
                user.delete()
            return Response(status=204)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)
        except Exception as e:
            return Response({"error": str(e)}, status=400)


class AdminChatSessionsAPIView(APIView):
    """
    APIView for admin to view and manage chat sessions from both regular and Gemini chat apps.

    GET: List all chat sessions with optional filtering by user_id
    DELETE: Delete a chat session by session_id
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get(self, request, *args, **kwargs):
        try:
            # Get query parameters
            user_id = request.GET.get('user_id')

            # Get regular chat sessions
            # regular_sessions = RegularChatSession.objects.all()
            # if user_id:
            #     regular_sessions = regular_sessions.filter(user_id=user_id)

            # Format the response
            response_data = {
                'regular_chat_sessions': [],
                'gemini_chat_sessions': []  # Empty list for backward compatibility
            }

            return Response(response_data)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

    def delete(self, request, *args, **kwargs):
        try:
            session_id = kwargs.get('session_id')
            if not session_id:
                return Response({"error": "session_id is required"}, status=400)

            session_type = request.data.get('type', 'regular')
            if session_type == 'regular':
                # try:
                #     session = RegularChatSession.objects.get(session_id=session_id)
                #     with transaction.atomic():
                #         session.delete()
                #     return Response(status=204)
                # except RegularChatSession.DoesNotExist:
                    return Response({"error": "Regular chat session not found"}, status=404)
            else:
                return Response({"error": "Invalid session type"}, status=400)
        except Exception as e:
            return Response({"error": str(e)}, status=400)


class AdminDashboardAPIView(APIView):
    """
    APIView for admin dashboard data.

    Provides statistics on:
    - Users (total, active, new)
    - Subscriptions (total, active, by plan)
    - Revenue (total, monthly, by plan)
    - AI Usage (total messages, sessions)
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get(self, request, *args, **kwargs):
        try:
            # Log request for debugging
            print(f"[AdminDashboard] Request received from user: {request.user.username}")
            print(f"[AdminDashboard] Request query params: {request.query_params}")
            
            # Time periods for filtering
            now = timezone.now()
            thirty_days_ago = now - timedelta(days=30)
            seven_days_ago = now - timedelta(days=7)
            
            # Validate request user is admin
            if not request.user.is_staff:
                return Response(
                    {"error": "Permission denied. Admin access required."},
                    status=status.HTTP_403_FORBIDDEN
                )

            # User statistics
            total_users = User.objects.count()
            active_users = User.objects.filter(is_active=True).count()
            new_users_month = User.objects.filter(date_joined__gte=thirty_days_ago).count()
            new_users_week = User.objects.filter(date_joined__gte=seven_days_ago).count()

            # Free and paid users statistics
            now = timezone.now()
            paid_users = User.objects.filter(
                subscriptions__status='active',
                subscriptions__end_date__isnull=True
            ).distinct().count() + User.objects.filter(
                subscriptions__status='active',
                subscriptions__end_date__gt=now
            ).distinct().count()
            free_users = total_users - paid_users

            # Subscription statistics
            total_subscriptions = Subscription.objects.count()
            active_subscriptions = Subscription.objects.filter(status='active').count()
            subscriptions_by_plan = Subscription.objects.values('plan').annotate(count=Count('id'))

            # Summary metrics for the last 30 days
            total_new_subscriptions = Subscription.objects.filter(
                start_date__gte=thirty_days_ago
            ).count()

            total_canceled_subscriptions = Subscription.objects.filter(
                status='canceled',
                canceled_at__gte=thirty_days_ago
            ).count()

            net_growth_30_days = total_new_subscriptions - total_canceled_subscriptions

            # Active Subscriptions Breakdown
            # 1. By status
            subscriptions_by_status = Subscription.objects.values('status').annotate(count=Count('id'))

            # Get additional subscription metrics from analytics
            try:
                subscription_metrics = get_subscription_metrics()
                # Convert any model instances to their string representations to prevent recursion
                if 'plan_distribution' in subscription_metrics:
                    subscription_metrics['plan_distribution'] = dict(subscription_metrics['plan_distribution'])
            except Exception as e:
                print(f"[AdminDashboard] Error getting subscription metrics: {str(e)}")
                subscription_metrics = {}

            # 2. By plan type (monthly vs yearly)
            subscriptions_by_billing_cycle = Subscription.objects.filter(
                status='active'
            ).values(
                'plan__billing_cycle'
            ).annotate(
                count=Count('id')
            )

            # 3. By subscription age
            thirty_days_ago = now - timedelta(days=30)
            ninety_days_ago = now - timedelta(days=90)
            one_year_ago = now - timedelta(days=365)

            new_subscriptions = Subscription.objects.filter(
                status='active',
                start_date__gte=thirty_days_ago
            ).count()

            growing_subscriptions = Subscription.objects.filter(
                status='active',
                start_date__lt=thirty_days_ago,
                start_date__gte=ninety_days_ago
            ).count()

            established_subscriptions = Subscription.objects.filter(
                status='active',
                start_date__lt=ninety_days_ago,
                start_date__gte=one_year_ago
            ).count()

            loyal_subscriptions = Subscription.objects.filter(
                status='active',
                start_date__lt=one_year_ago
            ).count()

            # 4. By plan name for active subscriptions
            active_subscriptions_by_plan = list(Subscription.objects.filter(
                status='active'
            ).values(
                'plan__name', 
                'plan__billing_cycle'
            ).annotate(
                count=Count('id')
            ))
            
            # Convert any Decimal to float to ensure JSON serialization
            for item in active_subscriptions_by_plan:
                if 'count' in item and hasattr(item['count'], 'to_integral_value'):
                    item['count'] = int(item['count'])

            # Revenue statistics - ensure we get numeric values
            total_revenue = float(Payment.objects.aggregate(total=Sum('amount'))['total'] or 0)
            monthly_revenue = float(Payment.objects.filter(created_at__gte=thirty_days_ago)
                                 .aggregate(total=Sum('amount'))['total'] or 0)
            
            # Convert QuerySet to list of dicts to prevent lazy evaluation issues
            revenue_by_plan = list(Payment.objects.values('subscription__plan').annotate(
                total=Sum('amount')
            ))
            
            # Convert Decimal to float for JSON serialization
            for item in revenue_by_plan:
                if 'total' in item and hasattr(item['total'], 'to_integral_value'):
                    item['total'] = float(item['total'])

            # AI Usage statistics 
            # total_regular_messages = ChatMessage.objects.count()
            # total_regular_sessions = RegularChatSession.objects.count()
            # new_regular_sessions_month = RegularChatSession.objects.filter(created_at__gte=thirty_days_ago).count()

            # Messages by sender type
            # user_messages = ChatMessage.objects.filter(sender='user').count()
            # assistant_messages = ChatMessage.objects.filter(sender='assistant').count()

            # Average messages per session
            avg_messages_per_session = 0
            # if total_regular_sessions > 0:
            #     avg_messages_per_session = total_regular_messages / total_regular_sessions

            # Active users using chat in the last 30 days
            # active_chat_users = User.objects.filter(
            #     chat_messages__created_at__gte=thirty_days_ago
            # ).distinct().count()

            # Most active users (top 10)
            # most_active_users = User.objects.filter(
            #     chat_messages__created_at__gte=thirty_days_ago
            # ).annotate(
            #     message_count=Count('chat_messages')
            # ).order_by('-message_count')[:10].values('username', 'message_count')

            # Chat usage by hour of day (for the last 30 days)
            # chat_usage_by_hour = ChatMessage.objects.filter(
            #     created_at__gte=thirty_days_ago
            # ).annotate(
            #     hour=F('created_at__hour')
            # ).values('hour').annotate(
            #     count=Count('id')
            # ).order_by('hour')

            # User activity over time (last 30 days)
            # user_signups_by_day = User.objects.filter(
            #     date_joined__gte=thirty_days_ago
            # ).annotate(
            #     day=TruncDay('date_joined')
            # ).values('day').annotate(count=Count('id')).order_by('day')

            # Subscriptions over time (last 30 days)
            active_subscriptions_by_day = []
            new_subscriptions_by_day = []
            canceled_subscriptions_by_day = []
            net_growth_by_day = []

            for i in range(30):
                day = now - timedelta(days=i)
                day_start = timezone.datetime(day.year, day.month, day.day, 0, 0, 0, tzinfo=timezone.utc)
                day_end = timezone.datetime(day.year, day.month, day.day, 23, 59, 59, tzinfo=timezone.utc)

                # Count active subscriptions on this day
                active_count = Subscription.objects.filter(
                    Q(start_date__lte=day_end),
                    Q(end_date__gte=day_start) | Q(end_date__isnull=True),
                    status='active'
                ).count()

                # Count new subscriptions on this day
                new_count = Subscription.objects.filter(
                    start_date__gte=day_start,
                    start_date__lte=day_end
                ).count()

                # Count canceled subscriptions on this day
                canceled_count = Subscription.objects.filter(
                    status='canceled',
                    canceled_at__gte=day_start,
                    canceled_at__lte=day_end
                ).count()

                # Calculate net growth (new - canceled)
                net_growth = new_count - canceled_count

                active_subscriptions_by_day.append({
                    'day': day_start.date().isoformat(),
                    'count': active_count
                })

                new_subscriptions_by_day.append({
                    'day': day_start.date().isoformat(),
                    'count': new_count
                })

                canceled_subscriptions_by_day.append({
                    'day': day_start.date().isoformat(),
                    'count': canceled_count
                })

                net_growth_by_day.append({
                    'day': day_start.date().isoformat(),
                    'count': net_growth
                })

            # Chat activity over time (last 30 days)
            # chat_activity_by_day = ChatMessage.objects.filter(
            #     created_at__gte=thirty_days_ago
            # ).annotate(
            #     day=TruncDay('created_at')
            # ).values('day').annotate(count=Count('id')).order_by('day')

            # User Engagement Metrics
            # 1. Login activity
            # login_count_30_days = UserActivity.objects.filter(
            #     activity_type=UserActivity.LOGIN,
            #     timestamp__gte=thirty_days_ago
            # ).count()

            # unique_login_users_30_days = UserActivity.objects.filter(
            #     activity_type=UserActivity.LOGIN,
            #     timestamp__gte=thirty_days_ago
            # ).values('user').distinct().count()

            # 2. Activity breakdown by type
            # activity_by_type = UserActivity.objects.filter(
            #     timestamp__gte=thirty_days_ago
            # ).values('activity_type').annotate(count=Count('id')).order_by('-count')

            # 3. Most active users (by total activity)
            # most_active_users_by_activity = UserActivity.objects.filter(
            #     timestamp__gte=thirty_days_ago
            # ).values('user__username').annotate(
            #     activity_count=Count('id')
            # ).order_by('-activity_count')[:10]

            # 4. User activity trends over time (daily for last 30 days)
            # user_activity_by_day = UserActivity.objects.filter(
            #     timestamp__gte=thirty_days_ago
            # ).annotate(
            #     day=TruncDay('timestamp')
            # ).values('day').annotate(count=Count('id')).order_by('day')

            # 5. Activity by hour of day
            # activity_by_hour = UserActivity.objects.filter(
            #     timestamp__gte=thirty_days_ago
            # ).annotate(
            #     hour=F('timestamp__hour')
            # ).values('hour').annotate(
            #     count=Count('id')
            # ).order_by('hour')

            # 6. Feature usage breakdown
            # feature_usage = {
            #     'chat': UserActivity.objects.filter(
            #         activity_type__in=[UserActivity.CHAT_SESSION_CREATE, UserActivity.CHAT_MESSAGE_SEND],
            #         timestamp__gte=thirty_days_ago
            #     ).count(),
            #     'study': UserActivity.objects.filter(
            #         activity_type__in=[UserActivity.STUDY_SESSION_CREATE, UserActivity.STUDY_CHALLENGE_CREATE, UserActivity.STUDY_CHALLENGE_UPDATE],
            #         timestamp__gte=thirty_days_ago
            #     ).count(),
            #     'reports': UserActivity.objects.filter(
            #         activity_type__in=[UserActivity.REPORT_CREATE, UserActivity.REPORT_GENERATE, UserActivity.REPORT_EMAIL],
            #         timestamp__gte=thirty_days_ago
            #     ).count(),
            #     'profile': UserActivity.objects.filter(
            #         activity_type=UserActivity.PROFILE_UPDATE,
            #         timestamp__gte=thirty_days_ago
            #     ).count(),
            # }

            # 7. User retention (users who logged in both this week and last week)
            # this_week = now - timedelta(days=7)
            # last_week = this_week - timedelta(days=7)

            # users_active_this_week = set(UserActivity.objects.filter(
            #     timestamp__gte=this_week,
            #     user__isnull=False
            # ).values_list('user', flat=True).distinct())

            # users_active_last_week = set(UserActivity.objects.filter(
            #     timestamp__gte=last_week,
            #     timestamp__lt=this_week,
            #     user__isnull=False
            # ).values_list('user', flat=True).distinct())

            # retained_users = len(users_active_this_week.intersection(users_active_last_week))
            # retention_rate = 0
            # if users_active_last_week:
            #     retention_rate = (retained_users / len(users_active_last_week)) * 100

            # 8. Profile completion statistics
            # avg_profile_completion = User.objects.filter(is_active=True).aggregate(
            #     avg_completion=models.Avg('profile_completion_percentage')
            # )['avg_completion'] or 0

            # profile_completion_distribution = {
            #     'complete': User.objects.filter(profile_completion_percentage=100).count(),
            #     'high': User.objects.filter(profile_completion_percentage__gte=75, profile_completion_percentage__lt=100).count(),
            #     'medium': User.objects.filter(profile_completion_percentage__gte=50, profile_completion_percentage__lt=75).count(),
            #     'low': User.objects.filter(profile_completion_percentage__gte=25, profile_completion_percentage__lt=50).count(),
            #     'minimal': User.objects.filter(profile_completion_percentage__lt=25).count(),
            # }

            # Forum statistics
            total_threads = Thread.objects.count()
            total_replies = Reply.objects.count()

            # Reports statistics
            total_reports = Report.objects.count()
            pending_reports = Report.objects.filter(status='pending').count()
            resolved_reports = Report.objects.filter(status='resolved').count()
            dismissed_reports = Report.objects.filter(status='dismissed').count()

            # Reports by type
            thread_reports = Report.objects.filter(content_type='thread').count()
            reply_reports = Report.objects.filter(content_type='reply').count()

            # Reports by reason
            reports_by_reason = Report.objects.values('reason').annotate(count=Count('id'))

            # Recent reports
            recent_reports = Report.objects.filter(
                created_at__gte=seven_days_ago
            ).order_by('-created_at')[:10].values(
                'id', 'content_type', 'reason', 'status', 'created_at',
                'reporter__username', 'thread__title', 'reply__content'
            )

            # Moderation actions
            total_mod_actions = ModerationAction.objects.count()
            recent_mod_actions = ModerationAction.objects.order_by('-created_at')[:10].values(
                'id', 'action_type', 'moderator__username', 'created_at',
                'thread__title', 'reply__content', 'user__username'
            )

            # Moderation actions by type
            mod_actions_by_type = ModerationAction.objects.values('action_type').annotate(count=Count('id'))

            # User warnings, suspensions, and bans
            total_warnings = UserWarning.objects.count()
            total_suspensions = UserSuspension.objects.count()
            total_bans = UserBan.objects.count()
            active_suspensions = UserSuspension.objects.filter(is_active=True).count()
            active_bans = UserBan.objects.filter(is_active=True).count()

            # Thread and reply activity over time
            # threads_by_day = Thread.objects.filter(
            #     created_at__gte=thirty_days_ago
            # ).annotate(
            #     day=TruncDay('created_at')
            # ).values('day').annotate(
            #     count=Count('id')
            # ).order_by('day')

            # replies_by_day = Reply.objects.filter(
            #     created_at__gte=thirty_days_ago
            # ).annotate(
            #     day=TruncDay('created_at')
            # ).values('day').annotate(
            #     count=Count('id')
            # ).order_by('day')

            # Prepare response data with proper serialization
            try:
                # Helper function to convert values to native Python types
                def to_serializable(value):
                    if hasattr(value, 'to_integral_value'):
                        return float(value) if '.' in str(value) else int(value)
                    if hasattr(value, 'isoformat'):
                        return value.isoformat()
                    if isinstance(value, (list, tuple)):
                        return [to_serializable(v) for v in value]
                    if isinstance(value, dict):
                        return {k: to_serializable(v) for k, v in value.items()}
                    return value

                # Convert QuerySets to lists of dicts
                subscriptions_by_plan_list = [dict(item) for item in subscriptions_by_plan]
                subscriptions_by_status_list = [dict(item) for item in subscriptions_by_status]
                subscriptions_by_billing_cycle_list = [dict(item) for item in subscriptions_by_billing_cycle]

                # Convert Decimal to float for revenue data
                for item in revenue_by_plan:
                    if 'total' in item and hasattr(item['total'], 'to_integral_value'):
                        item['total'] = float(item['total'])

                # Prepare the response data
                response_data = {
                    'users': {
                        'total': total_users,
                        'active': active_users,
                        'new_this_month': new_users_month,
                        'new_this_week': new_users_week,
                        'paid': paid_users,
                        'free': free_users
                    },
                    'subscriptions': {
                        'total': total_subscriptions,
                        'active': active_subscriptions,
                        'by_plan': subscriptions_by_plan_list,
                        'by_status': subscriptions_by_status_list,
                        'by_billing_cycle': subscriptions_by_billing_cycle_list,
                        'metrics': subscription_metrics,
                        'growth': {
                            'new': total_new_subscriptions,
                            'canceled': total_canceled_subscriptions,
                            'net': net_growth_30_days
                        },
                        'by_age': {
                            'new': new_subscriptions,
                            'growing': growing_subscriptions,
                            'established': established_subscriptions,
                            'loyal': loyal_subscriptions
                        }
                    },
                    'revenue': {
                        'total': total_revenue,
                        'monthly': monthly_revenue,
                        'by_plan': revenue_by_plan
                    },
                    'ai_usage': {
                        'total_messages': 0,  # total_regular_messages,
                        'total_sessions': 0,  # total_regular_sessions,
                        'new_sessions_month': 0,  # new_regular_sessions_month,
                        'avg_messages_per_session': avg_messages_per_session,
                        'messages_by_type': {
                            'user': 0,  # user_messages,
                            'assistant': 0  # assistant_messages
                        }
                    },
                    'user_activity': {
                        'by_day': [],  # list(user_activity_by_day),
                        'by_hour': []  # list(activity_by_hour)
                    },
                    'feature_usage': {},
                    'retention': {},
                    'profile_completion': {},
                    'forum': {
                        'content': {
                            'total_threads': total_threads,
                            'total_replies': total_replies,
                            'activity': {}
                        },
                        'moderation': {
                            'reports': {
                                'total': total_reports,
                                'pending': pending_reports,
                                'resolved': resolved_reports,
                                'dismissed': dismissed_reports,
                                'by_type': {
                                    'thread': thread_reports,
                                    'reply': reply_reports
                                },
                                'by_reason': list(reports_by_reason),
                                'recent': list(recent_reports)
                            },
                            'actions': {
                                'total': total_mod_actions,
                                'by_type': list(mod_actions_by_type),
                                'recent': list(recent_mod_actions)
                            },
                            'user_actions': {
                                'warnings': {
                                    'total': total_warnings
                                },
                                'suspensions': {
                                    'total': total_suspensions,
                                    'active': active_suspensions
                                },
                                'bans': {
                                    'total': total_bans,
                                    'active': active_bans
                                }
                            }
                        }
                    },
                    'quick_actions': {
                        'users': {
                            'view_all': '/admin/users/',
                            'create_user': '/admin/users/create/',
                            'search_users': '/admin/users/?search=',
                            'active_users': '/admin/users/?is_active=true',
                            'inactive_users': '/admin/users/?is_active=false',
                            'admin_users': '/admin/users/?is_admin=true'
                        },
                        'subscriptions': {
                            'view_all': '/admin/subscriptions/',
                            'create_subscription': '/admin/subscriptions/create/',
                            'active_subscriptions': '/admin/subscriptions/?status=active',
                            'canceled_subscriptions': '/admin/subscriptions/?status=canceled',
                            'view_payments': '/admin/payments/',
                            'manage_plans': '/admin/plans/'
                        },
                        'chat_logs': {
                            'view_all': '/admin/chat-logs/',
                            'flagged_messages': '/admin/chat-logs/?is_flagged=true',
                            'recent_sessions': '/admin/chat-sessions/',
                            'search_messages': '/admin/chat-logs/?query='
                        },
                        'community_posts': {
                            'view_all_threads': '/admin/forum/content/?type=thread',
                            'view_all_replies': '/admin/forum/content/?type=reply',
                            'pending_reports': '/admin/forum/reports/?status=pending',
                            'locked_threads': '/admin/forum/content/?type=thread&is_locked=true',
                            'pinned_threads': '/admin/forum/content/?type=thread&is_pinned=true'
                        }
                    }
                }

                # Ensure all data is serializable
                serialized_data = to_serializable(response_data)
                return Response(serialized_data)

            except Exception as e:
                import traceback
                print(f"Error in AdminDashboardAPIView: {str(e)}\n{traceback.format_exc()}")
                return Response({"error": "An error occurred while processing the dashboard data"}, status=500)
        except Exception as e:
            import traceback
            print(f"Outer error in AdminDashboardAPIView: {str(e)}\n{traceback.format_exc()}")
            return Response({"error": "An error occurred while processing your request"}, status=500)


class StaticPageListCreateAPIView(APIView):
    """
    APIView for listing and creating static pages.

    GET: List all static pages 
    POST: Create a new static page
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get(self, request, *args, **kwargs):
        try:
            pages = StaticPage.objects.all()

            # Apply filters if provided
            title_filter = request.query_params.get('title', None)
            if title_filter:
                pages = pages.filter(title__icontains=title_filter)

            published_filter = request.query_params.get('is_published', None)
            if published_filter is not None:
                is_published = published_filter.lower() == 'true'
                pages = pages.filter(is_published=is_published)

            serializer = StaticPageSerializer(pages, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

    def post(self, request, *args, **kwargs):
        try:
            serializer = StaticPageSerializer(data=request.data)
            if serializer.is_valid():
                with transaction.atomic():
                    serializer.save()
                return Response(serializer.data, status=201)
            return Response(serializer.errors, status=400)
        except Exception as e:
            return Response({"error": str(e)}, status=400)


class StaticPageDetailAPIView(APIView):
    """
    APIView for retrieving, updating, and deleting a static page.

    GET: Retrieve a static page
    PUT: Update a static page 
    DELETE: Delete a static page
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get_object(self, pk=None, slug=None):
        try:
            if pk:
                return StaticPage.objects.get(pk=pk)
            elif slug:
                return StaticPage.objects.get(slug=slug)
            return None
        except StaticPage.DoesNotExist:
            return None
        except Exception as e:
            raise e

    def get(self, request, *args, **kwargs):
        try:
            pk = kwargs.get('pk')
            slug = request.query_params.get('slug')

            page = self.get_object(pk, slug)
            if not page:
                return Response({"error": "Static page not found"}, status=404)

            serializer = StaticPageSerializer(page)
            return Response(serializer.data)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

    def put(self, request, *args, **kwargs):
        try:
            pk = kwargs.get('pk')
            page = self.get_object(pk)
            if not page:
                return Response({"error": "Static page not found"}, status=404)

            serializer = StaticPageSerializer(page, data=request.data)
            if serializer.is_valid():
                with transaction.atomic():
                    serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=400)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

    def delete(self, request, *args, **kwargs):
        try:
            pk = kwargs.get('pk')
            page = self.get_object(pk)
            if not page:
                return Response({"error": "Static page not found"}, status=404)

            with transaction.atomic():
                page.delete()
            return Response(status=204)
        except Exception as e:
            return Response({"error": str(e)}, status=400)


class AdminReportsAPIView(APIView):
    """
    APIView for generating admin reports.

    GET: Generate reports based on the specified type and parameters

    Query Parameters:
    - report_type: Type of report to generate (revenue, refunds, chat_stats)
    - start_date: Start date for the report period (YYYY-MM-DD)
    - end_date: End date for the report period (YYYY-MM-DD)
    - group_by: How to group the data (day, week, month)
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get(self, request, *args, **kwargs):
        try:
            report_type = request.query_params.get('report_type', 'revenue')
            start_date_str = request.query_params.get('start_date')
            end_date_str = request.query_params.get('end_date')
            group_by = request.query_params.get('group_by', 'month')

            # Set default date range if not provided
            if not start_date_str:
                start_date = timezone.now() - timedelta(days=365)  # Default to last year
            else:
                try:
                    start_date = timezone.datetime.strptime(start_date_str, '%Y-%m-%d')
                    start_date = timezone.make_aware(start_date)
                except ValueError:
                    return Response({"error": "Invalid start_date format. Use YYYY-MM-DD."}, status=400)

            if not end_date_str:
                end_date = timezone.now()
            else:
                try:
                    end_date = timezone.datetime.strptime(end_date_str, '%Y-%m-%d')
                    end_date = timezone.make_aware(end_date)
                except ValueError:
                    return Response({"error": "Invalid end_date format. Use YYYY-MM-DD."}, status=400)

            # Generate the appropriate report based on report_type
            if report_type == 'revenue':
                return self.generate_revenue_report(start_date, end_date, group_by)
            elif report_type == 'refunds':
                return self.generate_refunds_report(start_date, end_date, group_by)
            elif report_type == 'chat_stats':
                return self.generate_chat_stats_report(start_date, end_date, group_by)
            elif report_type == 'monthly_revenue_breakdown':
                return self.generate_monthly_revenue_breakdown(start_date, end_date)
            else:
                return Response({"error": f"Invalid report_type: {report_type}"}, status=400)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

    def generate_revenue_report(self, start_date, end_date, group_by):
        """Generate a report on revenue for the specified period."""
        try:
            payments = Payment.objects.filter(created_at__gte=start_date, created_at__lte=end_date)

            # Group data based on the specified grouping
            if group_by == 'day':
                trunc_func = TruncDay('created_at')
                date_format = '%Y-%m-%d'
            elif group_by == 'week':
                trunc_func = TruncWeek('created_at')
                date_format = '%Y-%U'  # Year and week number
            else:  # Default to month
                trunc_func = TruncMonth('created_at')
                date_format = '%Y-%m'

            # Aggregate revenue by date
            revenue_by_date = payments.annotate(
                date=trunc_func
            ).values('date').annotate(
                total=Sum('amount'),
                count=Count('id')
            ).order_by('date')

            # Format the results
            formatted_results = []
            for item in revenue_by_date:
                formatted_results.append({
                    'date': item['date'].strftime(date_format),
                    'total': item['total'],
                    'count': item['count']
                })

            # Calculate summary statistics
            total_revenue = payments.aggregate(total=Sum('amount'))['total'] or 0
            total_transactions = payments.count()
            avg_transaction = total_revenue / total_transactions if total_transactions > 0 else 0

            # Breakdown by payment status
            status_breakdown = payments.values('status').annotate(
                total=Sum('amount'),
                count=Count('id')
            ).order_by('status')

            # Breakdown by plan type (if subscription is available)
            plan_breakdown = payments.filter(
                subscription__isnull=False
            ).values(
                'subscription__plan__name'
            ).annotate(
                total=Sum('amount'),
                count=Count('id')
            ).order_by('subscription__plan__name')

            # Breakdown by payment method
            payment_method_breakdown = payments.values('payment_method').annotate(
                total=Sum('amount'),
                count=Count('id')
            ).order_by('payment_method')

            response_data = {
                'report_type': 'revenue',
                'start_date': start_date.strftime('%Y-%m-%d'),
                'end_date': end_date.strftime('%Y-%m-%d'),
                'group_by': group_by,
                'summary': {
                    'total_revenue': total_revenue,
                    'total_transactions': total_transactions,
                    'avg_transaction': avg_transaction
                },
                'data': formatted_results,
                'breakdowns': {
                    'by_status': list(status_breakdown),
                    'by_plan': list(plan_breakdown),
                    'by_payment_method': list(payment_method_breakdown)
                }
            }

            return Response(response_data)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

    def generate_refunds_report(self, start_date, end_date, group_by):
        """Generate a report on refunds for the specified period."""
        try:
            # Assuming there's a refund field or status in the Payment model
            refunds = Payment.objects.filter(
                created_at__gte=start_date,
                created_at__lte=end_date,
                is_refund=True  # Adjust based on your actual model
            )

            # Group data based on the specified grouping
            if group_by == 'day':
                trunc_func = TruncDay('created_at')
                date_format = '%Y-%m-%d'
            elif group_by == 'week':
                trunc_func = TruncWeek('created_at')
                date_format = '%Y-%U'  # Year and week number
            else:  # Default to month
                trunc_func = TruncMonth('created_at')
                date_format = '%Y-%m'

            # Aggregate refunds by date
            refunds_by_date = refunds.annotate(
                date=trunc_func
            ).values('date').annotate(
                total=Sum('amount'),
                count=Count('id')
            ).order_by('date')

            # Format the results
            formatted_results = []
            for item in refunds_by_date:
                formatted_results.append({
                    'date': item['date'].strftime(date_format),
                    'total': item['total'],
                    'count': item['count']
                })

            # Calculate summary statistics
            total_refunds = refunds.aggregate(total=Sum('amount'))['total'] or 0
            total_refund_count = refunds.count()

            response_data = {
                'report_type': 'refunds',
                'start_date': start_date.strftime('%Y-%m-%d'),
                'end_date': end_date.strftime('%Y-%m-%d'),
                'group_by': group_by,
                'summary': {
                    'total_refunds': total_refunds,
                    'total_refund_count': total_refund_count
                },
                'data': formatted_results
            }

            return Response(response_data)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

    def generate_monthly_revenue_breakdown(self, start_date, end_date):
        """Generate a detailed monthly breakdown of revenue."""
        try:
            # Get all payments in the date range
            payments = Payment.objects.filter(created_at__gte=start_date, created_at__lte=end_date)

            # Group by month
            monthly_data = payments.annotate(
                month=TruncMonth('created_at')
            ).values('month').annotate(
                total=Sum('amount'),
                count=Count('id')
            ).order_by('month')

            # Format the monthly data
            formatted_months = []
            for item in monthly_data:
                month_str = item['month'].strftime('%Y-%m')
                formatted_months.append({
                    'month': month_str,
                    'total': item['total'],
                    'count': item['count']
                })

            # Get breakdowns for each month
            monthly_breakdowns = []
            for item in monthly_data:
                month_start = item['month']
                month_end = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
                month_end = timezone.datetime.combine(month_end, timezone.datetime.max.time())
                month_end = timezone.make_aware(month_end)

                month_payments = payments.filter(created_at__gte=month_start, created_at__lte=month_end)

                # Breakdown by payment status
                status_breakdown = month_payments.values('status').annotate(
                    total=Sum('amount'),
                    count=Count('id')
                ).order_by('status')

                # Breakdown by plan
                plan_breakdown = month_payments.filter(
                    subscription__isnull=False
                ).values(
                    'subscription__plan__name'
                ).annotate(
                    total=Sum('amount'),
                    count=Count('id')
                ).order_by('subscription__plan__name')

                # Breakdown by payment method
                payment_method_breakdown = month_payments.values('payment_method').annotate(
                    total=Sum('amount'),
                    count=Count('id')
                ).order_by('payment_method')

                monthly_breakdowns.append({
                    'month': month_start.strftime('%Y-%m'),
                    'total': item['total'],
                    'count': item['count'],
                    'breakdowns': {
                        'by_status': list(status_breakdown),
                        'by_plan': list(plan_breakdown),
                        'by_payment_method': list(payment_method_breakdown)
                    }
                })

            # Calculate overall summary
            total_revenue = payments.aggregate(total=Sum('amount'))['total'] or 0
            total_transactions = payments.count()
            avg_transaction = total_revenue / total_transactions if total_transactions > 0 else 0

            # Get overall breakdowns
            status_breakdown = payments.values('status').annotate(
                total=Sum('amount'),
                count=Count('id')
            ).order_by('-total')

            plan_breakdown = payments.filter(
                subscription__isnull=False
            ).values(
                'subscription__plan__name'
            ).annotate(
                total=Sum('amount'),
                count=Count('id')
            ).order_by('-total')

            payment_method_breakdown = payments.values('payment_method').annotate(
                total=Sum('amount'),
                count=Count('id')
            ).order_by('-total')

            response_data = {
                'report_type': 'monthly_revenue_breakdown',
                'start_date': start_date.strftime('%Y-%m-%d'),
                'end_date': end_date.strftime('%Y-%m-%d'),
                'summary': {
                    'total_revenue': total_revenue,
                    'total_transactions': total_transactions,
                    'avg_transaction': avg_transaction
                },
                'monthly_data': formatted_months,
                'monthly_breakdowns': monthly_breakdowns,
                'overall_breakdowns': {
                    'by_status': list(status_breakdown),
                    'by_plan': list(plan_breakdown),
                    'by_payment_method': list(payment_method_breakdown)
                }
            }

            return Response(response_data)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

    def generate_chat_stats_report(self, start_date, end_date, group_by):
        """Generate a report on chat statistics for the specified period."""
        try:
            # Get chat messages for the period
            # chat_messages = ChatMessage.objects.filter(
            #     created_at__gte=start_date,
            #     created_at__lte=end_date
            # )

            # Get chat sessions for the period
            # regular_sessions = RegularChatSession.objects.filter(
            #     created_at__gte=start_date,
            #     created_at__lte=end_date
            # )

            # Group data based on the specified grouping
            if group_by == 'day':
                trunc_func = TruncDay('created_at')
                date_format = '%Y-%m-%d'
            elif group_by == 'week':
                trunc_func = TruncWeek('created_at')
                date_format = '%Y-%U'  # Year and week number
            else:  # Default to month
                trunc_func = TruncMonth('created_at')
                date_format = '%Y-%m'

            # Aggregate messages by date
            # messages_by_date = chat_messages.annotate(
            #     date=trunc_func
            # ).values('date').annotate(
            #     count=Count('id')
            # ).order_by('date')

            # Aggregate regular sessions by date
            # regular_sessions_by_date = regular_sessions.annotate(
            #     date=trunc_func
            # ).values('date').annotate(
            #     count=Count('id')
            # ).order_by('date')

            # Format the results
            # formatted_messages = []
            # for item in messages_by_date:
            #     formatted_messages.append({
            #         'date': item['date'].strftime(date_format),
            #         'count': item['count']
            #     })

            # formatted_regular_sessions = []
            # for item in regular_sessions_by_date:
            #     formatted_regular_sessions.append({
            #         'date': item['date'].strftime(date_format),
            #         'count': item['count']
            #     })

            # Calculate summary statistics
            # total_messages = chat_messages.count()
            # total_regular_sessions = regular_sessions.count()

            # Messages by sender type
            # user_messages = chat_messages.filter(sender='user').count()
            # assistant_messages = chat_messages.filter(sender='assistant').count()

            # Average messages per session
            # avg_messages_per_session = 0
            # if total_regular_sessions > 0:
            #     avg_messages_per_session = total_messages / total_regular_sessions

            # Active users using chat in the period
            # active_chat_users = User.objects.filter(
            #     chat_messages__created_at__gte=start_date,
            #     chat_messages__created_at__lte=end_date
            # ).distinct().count()

            # Most active users (top 10)
            # most_active_users = User.objects.filter(
            #     chat_messages__created_at__gte=start_date,
            #     chat_messages__created_at__lte=end_date
            # ).annotate(
            #     message_count=Count('chat_messages')
            # ).order_by('-message_count')[:10].values('username', 'message_count')

            # Chat usage by hour of day
            # chat_usage_by_hour = chat_messages.annotate(
            #     hour=F('created_at__hour')
            # ).values('hour').annotate(
            #     count=Count('id')
            # ).order_by('hour')

            response_data = {
                'report_type': 'chat_stats',
                'start_date': start_date.strftime('%Y-%m-%d'),
                'end_date': end_date.strftime('%Y-%m-%d'),
                'group_by': group_by,
                'summary': {
                    # 'total_messages': total_messages,
                    # 'total_regular_sessions': total_regular_sessions,
                    # 'total_gemini_sessions': 0,  # Gemini sessions no longer used 
                    # 'total_sessions': total_regular_sessions,
                    # 'messages_by_sender': {
                    #     'user': user_messages,
                    #     'assistant': assistant_messages
                    # },
                    # 'avg_messages_per_session': round(avg_messages_per_session, 2),
                    # 'active_chat_users': active_chat_users
                },
                'data': {
                    # 'messages': formatted_messages,
                    # 'regular_sessions': formatted_regular_sessions,
                    # 'gemini_sessions': [],  # Empty list since Gemini sessions no longer used
                    # 'most_active_users': list(most_active_users),
                    # 'usage_by_hour': list(chat_usage_by_hour)
                }
            }

            return Response(response_data)
        except Exception as e:
            return Response({"error": str(e)}, status=400)
