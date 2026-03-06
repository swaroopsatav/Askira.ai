"""
App Status Middleware.

This middleware checks if the application is active and shows a message when it's not.
"""

from django.conf import settings
from django.http import HttpResponse
from django.template.loader import render_to_string


class AppStatusMiddleware:
    """
    Middleware to check if the application is active.
    
    If the application is not active, it returns a response with a message
    indicating that the app is not currently accessible.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        
    def __call__(self, request):
        # Check if the app is active
        if not getattr(settings, 'APP_ACTIVE', True):
            # Check if this is an API request
            if request.path.startswith('/api/'):
                # Return JSON response for API requests
                return HttpResponse(
                    '{"error": "App not active", "message": "This app is not currently accessible and the app developer is aware of the issue. You will be able to log in when the app is reactivated."}',
                    content_type='application/json',
                    status=503
                )
            else:
                # Return HTML response for non-API requests
                html_content = """
                <!DOCTYPE html>
                <html>
                <head>
                    <title>App Not Active</title>
                    <style>
                        body {
                            font-family: Arial, sans-serif;
                            text-align: center;
                            padding: 50px;
                            background-color: #f5f5f5;
                        }
                        .container {
                            background-color: white;
                            border-radius: 10px;
                            padding: 30px;
                            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
                            max-width: 600px;
                            margin: 0 auto;
                        }
                        h1 {
                            color: #333;
                        }
                        p {
                            color: #666;
                            font-size: 18px;
                            line-height: 1.5;
                        }
                    </style>
                </head>
                <body>
                    <div class="container">
                        <h1>App Not Active</h1>
                        <p>This app is not currently accessible and the app developer is aware of the issue.</p>
                        <p>You will be able to log in when the app is reactivated.</p>
                    </div>
                </body>
                </html>
                """
                return HttpResponse(html_content, content_type='text/html', status=503)
        
        # If the app is active, continue with the request
        return self.get_response(request)