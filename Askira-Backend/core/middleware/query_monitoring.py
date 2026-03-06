"""
Middleware for monitoring database queries.

This middleware tracks slow database queries and logs them for performance analysis.
It helps identify performance bottlenecks and optimize database usage.
"""

import logging
import time
from django.db import connection
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin
import json
import re

# Set up logging
logger = logging.getLogger(__name__)

class QueryMonitoringMiddleware(MiddlewareMixin):
    """
    Middleware that monitors database queries and logs slow queries.
    """

    def __init__(self, get_response=None):
        super().__init__(get_response)
        # Default threshold is 100ms, but can be overridden in settings
        self.slow_query_threshold = getattr(settings, 'SLOW_QUERY_THRESHOLD', 0.1)
        # Maximum number of queries to log per request
        self.max_queries_to_log = getattr(settings, 'MAX_QUERIES_TO_LOG', 20)
        # Whether to log all queries or only slow ones
        self.log_all_queries = getattr(settings, 'LOG_ALL_QUERIES', False)
        # Whether to log query parameters
        self.log_query_params = getattr(settings, 'LOG_QUERY_PARAMS', True)
        # Set async_mode attribute for Django 5.2+ compatibility
        self.async_mode = False

    def process_request(self, request):
        """Reset query stats at the beginning of each request."""
        request.query_stats = {
            'start_time': time.time(),
            'query_count': 0,
            'slow_queries': [],
        }

    def process_response(self, request, response):
        """Process and log query statistics at the end of each request."""
        if not hasattr(request, 'query_stats'):
            return response

        # Calculate total query time and count
        total_time = time.time() - request.query_stats['start_time']
        query_count = len(connection.queries)

        # Skip if no queries were executed
        if query_count == 0:
            return response

        # Log query statistics
        slow_queries = []
        total_query_time = 0

        for i, query in enumerate(connection.queries):
            query_time = float(query.get('time', 0))
            total_query_time += query_time

            # Check if this is a slow query
            if query_time >= self.slow_query_threshold or self.log_all_queries:
                # Clean up the SQL for better readability
                sql = query.get('sql', '')
                sql = re.sub(r'\s+', ' ', sql).strip()

                # Extract and format query parameters if available
                params = None
                if self.log_query_params and 'params' in query:
                    try:
                        params = json.loads(query['params'])
                    except (json.JSONDecodeError, TypeError):
                        params = query['params']

                # Add to slow queries list
                slow_queries.append({
                    'sql': sql,
                    'time': query_time,
                    'params': params
                })

                # Log immediately if it's a very slow query
                if query_time >= self.slow_query_threshold * 10:  # 10x threshold
                    logger.warning(
                        f"Very slow query detected ({query_time:.4f}s): {sql}"
                    )

        # Sort slow queries by time (descending)
        slow_queries.sort(key=lambda q: q['time'], reverse=True)

        # Limit the number of queries to log
        slow_queries = slow_queries[:self.max_queries_to_log]

        # Log summary
        if slow_queries:
            logger.info(
                f"Request to {request.path} executed {query_count} queries in {total_time:.4f}s "
                f"(DB time: {total_query_time:.4f}s). "
                f"Found {len(slow_queries)} slow queries."
            )

            # Log each slow query
            for i, query in enumerate(slow_queries):
                logger.info(
                    f"Slow query #{i+1} ({query['time']:.4f}s): {query['sql']}"
                )
                if query.get('params'):
                    logger.info(f"Parameters: {query['params']}")

        # Add query stats to response headers for debugging
        if settings.DEBUG:
            response['X-Query-Count'] = str(query_count)
            response['X-Query-Time'] = f"{total_query_time:.4f}"
            response['X-Slow-Queries'] = str(len(slow_queries))

        return response

# Helper function to analyze query patterns
def analyze_query_patterns(log_file=None, min_occurrences=5):
    """
    Analyze query patterns from logs to identify frequently executed queries.

    Args:
        log_file: Path to the log file to analyze
        min_occurrences: Minimum number of occurrences to consider a pattern

    Returns:
        dict: Dictionary of query patterns and their occurrence counts
    """
    if not log_file:
        logger.error("No log file specified for query pattern analysis")
        return {}

    # Placeholder for actual implementation
    # In a real implementation, this would parse the log file and identify patterns
    logger.info(f"Analyzing query patterns from {log_file}")

    # Return dummy data for now
    return {
        "SELECT * FROM users_user": 42,
        "SELECT * FROM subscriptions_subscription WHERE user_id = %s": 37,
        "SELECT * FROM activity_log_activitylog WHERE user_id = %s": 28,
    }
