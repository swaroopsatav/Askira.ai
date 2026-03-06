# Gemini Chat Module

This module provides AI-powered chat functionality using Google's Gemini API. It includes features for managing chat sessions, sending/receiving messages, and handling transcripts.

## Features

- **AI-Powered Chat**: Integration with Google's Gemini AI for natural language conversations
- **Session Management**: Track and manage chat sessions
- **Rate Limiting**: Prevent abuse with configurable rate limits
- **Transcripts**: Email chat session transcripts
- **RESTful API**: Easy integration with frontend applications

## API Documentation

Detailed API documentation is available at `/api/docs/` when running the development server.

### Authentication

All endpoints require JWT authentication. Include the token in the `Authorization` header:

```
Authorization: Bearer <your_jwt_token>
```

### Rate Limiting

- **Default Rate Limit**: 10 requests per minute per user
- **Headers**:
  - `X-RateLimit-Limit`: Maximum number of requests allowed
  - `X-RateLimit-Remaining`: Remaining number of requests
  - `X-RateLimit-Reset`: Timestamp when the rate limit resets

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | Yes | Google Gemini API key |
| `DEFAULT_FROM_EMAIL` | Yes | Default email address for sending transcripts |
| `EMAIL_BACKEND` | No | Email backend to use (default: console for development) |

## Error Handling

All error responses follow this format:

```json
{
    "error": "Error message",
    "code": "error_code"
}
```

### Common Error Codes

| Code | Status | Description |
|------|--------|-------------|
| `rate_limit_exceeded` | 429 | Too many requests |
| `invalid_request` | 400 | Invalid request data |
| `authentication_failed` | 401 | Invalid or missing authentication |
| `not_found` | 404 | Resource not found |
| `server_error` | 500 | Internal server error |

## Development

### Running Tests

```bash
python manage.py test gemini_chat.tests
```

### Generating API Schema

```bash
python manage.py spectacular --file schema.yml
```

## Deployment

1. Set up environment variables
2. Run database migrations
3. Configure your web server (Nginx/Apache)
4. Set up a production WSGI server (Gunicorn/uWSGI)
5. Configure HTTPS

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
