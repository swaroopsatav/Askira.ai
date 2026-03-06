import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.db.models import Q

from .models import Thread, ForumCategory
from .serializers import ThreadListSerializer
from users.permissions import IsStudent, IsAdmin

logger = logging.getLogger(__name__)

class ThreadSearchPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class SearchThreadsView(APIView):
    """
    API endpoint for searching forum threads.

    Allows users to search for threads in the forum containing specific text in the title or content.
    The search can be filtered by category, author, and pinned status.

    Query Parameters:
    - q: Search query text (required)
    - category: Optional category ID to limit search to a specific forum category
    - author: Optional author username to filter threads by author
    - is_pinned: Optional boolean to filter for pinned threads only
    - start_date: Optional start date to filter threads (format: YYYY-MM-DD)
    - end_date: Optional end date to filter threads (format: YYYY-MM-DD)
    - sort: Field to sort results by (default: '-created_at' for newest first)
    - highlight: Whether to highlight matching text in results (default: true)
    """
    permission_classes = []  # Allow any user to search
    pagination_class = ThreadSearchPagination

    def get(self, request, *args, **kwargs):
        # Get query parameters
        query = request.query_params.get('q', '')
        category_id = request.query_params.get('category', None)
        author_username = request.query_params.get('author', None)
        is_pinned_str = request.query_params.get('is_pinned', None)
        start_date_str = request.query_params.get('start_date', None)
        end_date_str = request.query_params.get('end_date', None)
        sort_by = request.query_params.get('sort', '-created_at')
        highlight = request.query_params.get('highlight', 'true').lower() == 'true'

        if not query:
            return Response({'error': 'Search query is required'}, status=status.HTTP_400_BAD_REQUEST)

        # Parse dates if provided
        start_date = None
        end_date = None

        if start_date_str:
            try:
                from django.utils.dateparse import parse_date
                start_date = parse_date(start_date_str)
                if start_date:
                    from django.utils import timezone
                    import datetime
                    start_date = timezone.make_aware(datetime.datetime.combine(start_date, datetime.time.min))
            except Exception as e:
                return Response({'error': f'Invalid start_date format. Use YYYY-MM-DD. Error: {str(e)}'}, 
                               status=status.HTTP_400_BAD_REQUEST)

        if end_date_str:
            try:
                from django.utils.dateparse import parse_date
                end_date = parse_date(end_date_str)
                if end_date:
                    from django.utils import timezone
                    import datetime
                    end_date = timezone.make_aware(datetime.datetime.combine(end_date, datetime.time.max))
            except Exception as e:
                return Response({'error': f'Invalid end_date format. Use YYYY-MM-DD. Error: {str(e)}'}, 
                               status=status.HTTP_400_BAD_REQUEST)

        # Parse is_pinned if provided
        is_pinned = None
        if is_pinned_str is not None:
            is_pinned = is_pinned_str.lower() == 'true'

        # Validate sort field
        valid_sort_fields = ['created_at', '-created_at', 'updated_at', '-updated_at', 
                            'title', '-title', 'views_count', '-views_count']
        if sort_by not in valid_sort_fields:
            return Response({'error': f'Invalid sort field. Must be one of: {", ".join(valid_sort_fields)}'}, 
                           status=status.HTTP_400_BAD_REQUEST)

        # Get threads accessible to the user
        if request.user.is_authenticated:
            threads = Thread.get_threads_for_user(request.user)
        else:
            # For unauthenticated users, only show threads in public categories
            public_categories = ForumCategory.objects.filter(user_role='all')
            threads = Thread.objects.filter(category__in=public_categories)

        # Perform the search
        try:
            # Apply search query
            search_query = Q(title__icontains=query) | Q(content__icontains=query)
            search_results = threads.filter(search_query)

            # Apply filters
            if category_id:
                try:
                    category = ForumCategory.objects.get(id=category_id)
                    # Check if user can access this category
                    if request.user.is_authenticated:
                        if not category.can_user_access(request.user):
                            return Response({'error': 'You do not have permission to access this category'}, 
                                          status=status.HTTP_403_FORBIDDEN)
                    elif category.user_role != 'all':
                        return Response({'error': 'You do not have permission to access this category'}, 
                                      status=status.HTTP_403_FORBIDDEN)
                    
                    search_results = search_results.filter(category=category)
                except ForumCategory.DoesNotExist:
                    return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)

            if author_username:
                search_results = search_results.filter(author__username=author_username)

            if is_pinned is not None:
                search_results = search_results.filter(is_pinned=is_pinned)

            if start_date:
                search_results = search_results.filter(created_at__gte=start_date)

            if end_date:
                search_results = search_results.filter(created_at__lte=end_date)

            # Apply sorting
            search_results = search_results.order_by(sort_by)

            # Apply pagination
            paginator = self.pagination_class()
            paginated_results = paginator.paginate_queryset(search_results, request)

            # Serialize the results
            serializer = ThreadListSerializer(paginated_results, many=True)
            serialized_data = serializer.data

            # Add highlighting if requested
            if highlight and query:
                for item in serialized_data:
                    item['highlighted_title'] = self.highlight_text(item['title'], query)
                    item['highlighted_content'] = self.highlight_text(item['content'], query)

            # Add search metadata
            metadata = {
                'query': query,
                'total_results': search_results.count(),
                'filters': {
                    'category': category_id,
                    'author': author_username,
                    'is_pinned': is_pinned_str,
                    'start_date': start_date_str,
                    'end_date': end_date_str
                }
            }

            # Return paginated response with metadata
            response = paginator.get_paginated_response(serialized_data)
            response.data['metadata'] = metadata
            return response

        except Exception as e:
            logger.exception(f"Error searching threads: {str(e)}")
            return Response({'error': f"Error searching threads: {str(e)}"}, 
                           status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def highlight_text(self, text, query):
        """
        Highlight the query terms in the text by wrapping them in <mark> tags.

        Args:
            text: The original text
            query: The search query

        Returns:
            Text with query terms highlighted
        """
        if not text or not query:
            return text

        import re

        # For multi-word queries, try to highlight the exact phrase first
        query_words = query.split()
        highlighted = text

        if len(query_words) > 1:
            # Highlight the exact phrase
            pattern = re.compile(re.escape(query), re.IGNORECASE)
            highlighted = pattern.sub(r'<mark>\g<0></mark>', highlighted)

            # Then highlight individual words that weren't part of the exact phrase
            for word in query_words:
                if len(word) > 2:  # Skip very short words
                    # Only highlight whole words that aren't already highlighted
                    pattern = re.compile(r'\b(' + re.escape(word) + r')\b(?![^<]*>)', re.IGNORECASE)
                    highlighted = pattern.sub(r'<mark>\1</mark>', highlighted)
        else:
            # For single-word queries, just highlight all occurrences
            pattern = re.compile(re.escape(query), re.IGNORECASE)
            highlighted = pattern.sub(r'<mark>\g<0></mark>', highlighted)

        return highlighted