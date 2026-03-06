"""
API Documentation for Gemini Chat

This module documents the available API endpoints for the Gemini chat functionality.
"""

CHAT_API_DOCS = {
    "Chat API": {
        "endpoints": [
            {
                "name": "Start Chat Session",
                "path": "/api/chat/sessions/start/",
                "method": "POST",
                "description": "Start a new chat session",
                "authentication": "Required (JWT)",
                "request": {
                    "content-type": "application/json",
                    "body": {
                        "user_id": "string (optional)",
                        "context": "object (optional)"
                    }
                },
                "response": {
                    "200": {
                        "description": "Session created successfully",
                        "body": {
                            "session_id": "string",
                            "created_at": "datetime"
                        }
                    },
                    "400": "Invalid request",
                    "401": "Unauthorized"
                },
                "rate_limit": "10 requests per minute per user"
            },
            {
                "name": "Send Message",
                "path": "/api/chat/",
                "method": "POST",
                "description": "Send a message to the AI assistant",
                "authentication": "Required (JWT)",
                "request": {
                    "content-type": "application/json",
                    "body": {
                        "message": "string (required)",
                        "session_id": "string (optional)"
                    }
                },
                "response": {
                    "200": {
                        "description": "Message processed successfully",
                        "body": {
                            "response": "string",
                            "session_id": "string"
                        }
                    },
                    "400": "Invalid request or missing message",
                    "401": "Unauthorized",
                    "429": "Rate limit exceeded"
                },
                "rate_limit": "10 requests per minute per user"
            },
            {
                "name": "Complete Chat Session",
                "path": "/api/chat/sessions/complete/",
                "method": "POST",
                "description": "Mark a chat session as completed",
                "authentication": "Required (JWT)",
                "request": {
                    "content-type": "application/json",
                    "body": {
                        "session_id": "string (required)"
                    }
                },
                "response": {
                    "200": {
                        "description": "Session completed successfully",
                        "body": {
                            "status": "completed",
                            "session_id": "string"
                        }
                    },
                    "400": "Invalid request or session not found",
                    "401": "Unauthorized"
                }
            },
            {
                "name": "Email Chat Transcript",
                "path": "/api/chat/sessions/email-transcript/",
                "method": "POST",
                "description": "Email a transcript of the chat session",
                "authentication": "Required (JWT)",
                "request": {
                    "content-type": "application/json",
                    "body": {
                        "session_id": "string (required)",
                        "email": "string (optional)"
                    }
                },
                "response": {
                    "200": {
                        "description": "Transcript sent successfully",
                        "body": {
                            "status": "email_sent",
                            "email": "string"
                        }
                    },
                    "400": "Invalid request or missing email",
                    "401": "Unauthorized",
                    "404": "Session not found"
                }
            }
        ]
    },
    "Error Responses": {
        "400": {
            "description": "Bad Request - The request was invalid or cannot be served.",
            "body": {
                "error": "string - Error message"
            }
        },
        "401": {
            "description": "Unauthorized - Authentication failed or user doesn't have permissions.",
            "body": {
                "error": "string - Error message"
            }
        },
        "404": {
            "description": "Not Found - The requested resource doesn't exist.",
            "body": {
                "error": "string - Error message"
            }
        },
        "429": {
            "description": "Too Many Requests - Rate limit exceeded.",
            "body": {
                "error": "Rate limit exceeded. Please try again later.",
                "retry_after": "int - Seconds to wait before next request"
            }
        },
        "500": {
            "description": "Internal Server Error - An unexpected error occurred.",
            "body": {
                "error": "string - Error message"
            }
        }
    }
}
