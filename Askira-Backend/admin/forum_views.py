from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from .permissions import IsAdminUser
from .throttles import AdminRateThrottle
from forum.models import Report, Thread, Reply, UserBan
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class AdminForumReportsAPIView(APIView):
    """
    APIView for admin to view and manage forum reports.

    GET: List all reports with optional filtering
    PUT: Update a report's status 
    """
    permission_classes = [IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get(self, request, *args, **kwargs):
        try:
            # Get query parameters for filtering
            status_filter = request.query_params.get('status')
            report_type = request.query_params.get('type')

            # Start with all reports
            reports = Report.objects.all().order_by('-created_at')

            # Apply filters if provided
            if status_filter:
                reports = reports.filter(status=status_filter)

            if report_type:
                reports = reports.filter(content_type=report_type)

            # Format the response
            response_data = []
            for report in reports:
                report_data = {
                    'id': report.id,
                    'reporter': {
                        'id': report.reporter.id,
                        'username': report.reporter.username
                    },
                    'content_type': report.content_type,
                    'reason': report.reason,
                    'details': report.details,
                    'status': report.status,
                    'created_at': report.created_at,
                    'updated_at': report.updated_at,
                }

                # Add content-specific data
                if report.content_type == 'thread' and report.thread:
                    report_data['content'] = {
                        'id': report.thread.id,
                        'title': report.thread.title,
                        'author': report.thread.author.username,
                        'created_at': report.thread.created_at
                    }
                elif report.content_type == 'reply' and report.reply:
                    report_data['content'] = {
                        'id': report.reply.id,
                        'thread_id': report.reply.thread.id,
                        'thread_title': report.reply.thread.title,
                        'author': report.reply.author.username,
                        'created_at': report.reply.created_at
                    }

                response_data.append(report_data)

            return Response(response_data)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def put(self, request, *args, **kwargs):
        try:
            report_id = kwargs.get('report_id')
            if not report_id:
                return Response({"error": "report_id is required"},
                                status=status.HTTP_400_BAD_REQUEST)

            try:
                report = Report.objects.get(id=report_id)
            except Report.DoesNotExist:
                return Response({"error": "Report not found"},
                                status=status.HTTP_404_NOT_FOUND)

            # Update report status
            new_status = request.data.get('status')
            if new_status and new_status in dict(Report.REPORT_STATUS).keys():
                report.status = new_status
                report.reviewed_by = request.user
                report.save()

                return Response({
                    'id': report.id,
                    'status': report.status,
                    'message': f"Report status updated to {report.status}"
                })
            else:
                return Response({"error": "Invalid status"},
                                status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AdminForumContentAPIView(APIView):
    """
    APIView for admin to moderate forum content.

    GET: List threads or replies with optional filtering
    PUT: Update a thread or reply (lock, pin, etc.)
    DELETE: Delete a thread or reply
    """
    permission_classes = [IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get(self, request, *args, **kwargs):
        try:
            content_type = request.query_params.get('type', 'thread')

            if content_type == 'thread':
                return self._get_threads(request)
            elif content_type == 'reply':
                return self._get_replies(request)
            else:
                return Response({"error": "Invalid content type"},
                                status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def _get_threads(self, request):
        try:
            # Get query parameters for filtering
            category_id = request.query_params.get('category_id')
            author_id = request.query_params.get('author_id')
            is_pinned = request.query_params.get('is_pinned')
            is_locked = request.query_params.get('is_locked')
            search_term = request.query_params.get('search')

            # Start with all threads
            threads = Thread.objects.all().order_by('-created_at')

            # Apply filters if provided
            if category_id:
                threads = threads.filter(category_id=category_id)

            if author_id:
                threads = threads.filter(author_id=author_id)

            if is_pinned is not None:
                is_pinned_bool = is_pinned.lower() == 'true'
                threads = threads.filter(is_pinned=is_pinned_bool)

            if is_locked is not None:
                is_locked_bool = is_locked.lower() == 'true'
                threads = threads.filter(is_locked=is_locked_bool)

            if search_term:
                threads = threads.filter(
                    Q(title__icontains=search_term) |
                    Q(content__icontains=search_term)
                )

            # Format the response
            response_data = []
            for thread in threads:
                thread_data = {
                    'id': thread.id,
                    'title': thread.title,
                    'category': {
                        'id': thread.category.id,
                        'name': thread.category.name
                    },
                    'author': {
                        'id': thread.author.id,
                        'username': thread.author.username
                    },
                    'created_at': thread.created_at,
                    'updated_at': thread.updated_at,
                    'is_pinned': thread.is_pinned,
                    'is_locked': thread.is_locked,
                    'views_count': thread.views_count,
                    'replies_count': thread.replies.count(),
                    'slug': thread.slug
                }
                response_data.append(thread_data)

            return Response(response_data)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def _get_replies(self, request):
        try:
            # Get query parameters for filtering
            thread_id = request.query_params.get('thread_id')
            author_id = request.query_params.get('author_id')
            search_term = request.query_params.get('search')

            # Start with all replies
            replies = Reply.objects.all().order_by('-created_at')

            # Apply filters if provided
            if thread_id:
                replies = replies.filter(thread_id=thread_id)

            if author_id:
                replies = replies.filter(author_id=author_id)

            if search_term:
                replies = replies.filter(content__icontains=search_term)

            # Format the response
            response_data = []
            for reply in replies:
                reply_data = {
                    'id': reply.id,
                    'thread': {
                        'id': reply.thread.id,
                        'title': reply.thread.title
                    },
                    'author': {
                        'id': reply.author.id,
                        'username': reply.author.username
                    },
                    'content': reply.content,
                    'created_at': reply.created_at,
                    'updated_at': reply.updated_at,
                    'is_solution': reply.is_solution
                }
                response_data.append(reply_data)

            return Response(response_data)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def put(self, request, *args, **kwargs):
        try:
            content_type = request.data.get('type')
            content_id = kwargs.get('content_id')

            if not content_type or not content_id:
                return Response({"error": "type and content_id are required"},
                                status=status.HTTP_400_BAD_REQUEST)

            if content_type == 'thread':
                return self._update_thread(request, content_id)
            elif content_type == 'reply':
                return self._update_reply(request, content_id)
            else:
                return Response({"error": "Invalid content type"},
                                status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def _update_thread(self, request, thread_id):
        try:
            try:
                thread = Thread.objects.get(id=thread_id)
            except Thread.DoesNotExist:
                return Response({"error": "Thread not found"},
                                status=status.HTTP_404_NOT_FOUND)

            # Update thread properties
            if 'is_pinned' in request.data:
                thread.is_pinned = request.data.get('is_pinned')

            if 'is_locked' in request.data:
                thread.is_locked = request.data.get('is_locked')

            thread.save()

            return Response({
                'id': thread.id,
                'is_pinned': thread.is_pinned,
                'is_locked': thread.is_locked,
                'message': "Thread updated successfully"
            })
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def _update_reply(self, request, reply_id):
        try:
            try:
                reply = Reply.objects.get(id=reply_id)
            except Reply.DoesNotExist:
                return Response({"error": "Reply not found"},
                                status=status.HTTP_404_NOT_FOUND)

            # Update reply properties
            if 'is_solution' in request.data:
                reply.is_solution = request.data.get('is_solution')

            reply.save()

            return Response({
                'id': reply.id,
                'is_solution': reply.is_solution,
                'message': "Reply updated successfully"
            })
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, *args, **kwargs):
        try:
            content_type = request.query_params.get('type')
            content_id = kwargs.get('content_id')

            if not content_type or not content_id:
                return Response({"error": "type and content_id are required"},
                                status=status.HTTP_400_BAD_REQUEST)

            if content_type == 'thread':
                try:
                    thread = Thread.objects.get(id=content_id)
                    thread.delete()
                    return Response({"message": "Thread deleted successfully"},
                                    status=status.HTTP_204_NO_CONTENT)
                except Thread.DoesNotExist:
                    return Response({"error": "Thread not found"},
                                    status=status.HTTP_404_NOT_FOUND)
            elif content_type == 'reply':
                try:
                    reply = Reply.objects.get(id=content_id)
                    reply.delete()
                    return Response({"message": "Reply deleted successfully"},
                                    status=status.HTTP_204_NO_CONTENT)
                except Reply.DoesNotExist:
                    return Response({"error": "Reply not found"},
                                    status=status.HTTP_404_NOT_FOUND)
            else:
                return Response({"error": "Invalid content type"},
                                status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AdminUserBanAPIView(APIView):
    """
    APIView for admin to manage user bans.

    GET: List all user bans
    POST: Create a new user ban
    PUT: Update a user ban 
    DELETE: Remove a user ban
    """
    permission_classes = [IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get(self, request, *args, **kwargs):
        try:
            # Get query parameters for filtering
            user_id = request.query_params.get('user_id')
            is_active = request.query_params.get('is_active')

            # Start with all bans
            bans = UserBan.objects.all().order_by('-start_date')

            # Apply filters if provided
            if user_id:
                bans = bans.filter(user_id=user_id)

            if is_active is not None:
                is_active_bool = is_active.lower() == 'true'
                bans = bans.filter(is_active=is_active_bool)

            # Format the response
            response_data = []
            for ban in bans:
                ban_data = {
                    'id': ban.id,
                    'user': {
                        'id': ban.user.id,
                        'username': ban.user.username
                    },
                    'banned_by': {
                        'id': ban.banned_by.id,
                        'username': ban.banned_by.username
                    },
                    'reason': ban.reason,
                    'start_date': ban.start_date,
                    'end_date': ban.end_date,
                    'is_active': ban.is_active
                }
                response_data.append(ban_data)

            return Response(response_data)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def post(self, request, *args, **kwargs):
        try:
            user_id = request.data.get('user_id')
            reason = request.data.get('reason')
            end_date = request.data.get('end_date')  # Optional

            if not user_id or not reason:
                return Response({"error": "user_id and reason are required"},
                                status=status.HTTP_400_BAD_REQUEST)

            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return Response({"error": "User not found"},
                                status=status.HTTP_404_NOT_FOUND)

            # Create the ban
            ban = UserBan(
                user=user,
                banned_by=request.user,
                reason=reason,
                end_date=end_date
            )
            ban.save()

            return Response({
                'id': ban.id,
                'user': {
                    'id': ban.user.id,
                    'username': ban.user.username
                },
                'reason': ban.reason,
                'start_date': ban.start_date,
                'end_date': ban.end_date,
                'is_active': ban.is_active,
                'message': "User banned successfully"
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def put(self, request, *args, **kwargs):
        try:
            ban_id = kwargs.get('ban_id')
            if not ban_id:
                return Response({"error": "ban_id is required"},
                                status=status.HTTP_400_BAD_REQUEST)

            try:
                ban = UserBan.objects.get(id=ban_id)
            except UserBan.DoesNotExist:
                return Response({"error": "Ban not found"},
                                status=status.HTTP_404_NOT_FOUND)

            # Update ban properties
            if 'reason' in request.data:
                ban.reason = request.data.get('reason')

            if 'end_date' in request.data:
                ban.end_date = request.data.get('end_date')

            if 'is_active' in request.data:
                ban.is_active = request.data.get('is_active')

            ban.save()

            return Response({
                'id': ban.id,
                'reason': ban.reason,
                'end_date': ban.end_date,
                'is_active': ban.is_active,
                'message': "Ban updated successfully"
            })
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, *args, **kwargs):
        try:
            ban_id = kwargs.get('ban_id')
            if not ban_id:
                return Response({"error": "ban_id is required"},
                                status=status.HTTP_400_BAD_REQUEST)

            try:
                ban = UserBan.objects.get(id=ban_id)
            except UserBan.DoesNotExist:
                return Response({"error": "Ban not found"},
                                status=status.HTTP_404_NOT_FOUND)

            # Instead of deleting, just deactivate the ban
            ban.is_active = False
            ban.end_date = timezone.now()
            ban.save()

            return Response({"message": "Ban removed successfully"},
                            status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
