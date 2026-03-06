from rest_framework.pagination import PageNumberPagination, LimitOffsetPagination, CursorPagination
from rest_framework.response import Response
from .utils import api_response


class StandardResultsSetPagination(PageNumberPagination):
    """
    Standard pagination class for list views.
    """
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

    def get_paginated_response(self, data):
        """
        Return a paginated style `Response` object using the api_response format.
        """
        return api_response(
            data=data,
            message="Data retrieved successfully",
            meta={
                'count': self.page.paginator.count,
                'next': self.get_next_link(),
                'previous': self.get_previous_link(),
                'page_size': self.page_size,
                'current_page': self.page.number,
                'total_pages': self.page.paginator.num_pages,
            },
            request=self.request
        )


class LimitOffsetResultsSetPagination(LimitOffsetPagination):
    """
    Limit-offset pagination class for list views.
    """
    default_limit = 10
    limit_query_param = 'limit'
    offset_query_param = 'offset'
    max_limit = 100

    def get_paginated_response(self, data):
        """
        Return a paginated style `Response` object using the api_response format.
        """
        return api_response(
            data=data,
            message="Data retrieved successfully",
            meta={
                'count': self.count,
                'next': self.get_next_link(),
                'previous': self.get_previous_link(),
                'limit': self.limit,
                'offset': self.offset,
            },
            request=self.request
        )


class CursorResultsSetPagination(CursorPagination):
    """
    Cursor-based pagination for efficient pagination of large datasets.

    This pagination style does not use page numbers, but instead uses a cursor 
    to keep track of the current position in the result set. This is more efficient
    for large datasets as it doesn't require counting the total number of items.

    It's particularly useful for:
    - Infinite scrolling interfaces
    - Real-time data feeds  
    - Very large datasets where counting is expensive
    """
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100
    ordering = '-created_at'  # Default ordering by creation date (newest first)

    def get_paginated_response(self, data):
        """
        Return a paginated style `Response` object using the api_response format.
        """
        return api_response(
            data=data,
            message="Data retrieved successfully",
            meta={
                'next': self.get_next_link(),
                'previous': self.get_previous_link(),
                'page_size': self.page_size,
            },
            request=self.request
        )
