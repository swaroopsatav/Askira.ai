"""
API client utilities for the Askira project.

This module provides utilities for making API calls to external services
with features like retry logic, error handling, and logging.
"""
import logging
import os
from typing import Tuple, Dict, List, Any, Optional
from django.conf import settings

logger = logging.getLogger(__name__)

class APIClientError(Exception):
    """Base exception for API client errors."""
    pass

class RetryableAPIError(APIClientError):
    """Exception for API errors that can be retried."""
    pass

class APIClient:
    """
    Base class for API clients with common functionality.

    This class provides common functionality for API clients, including:
    - Retry logic
    - Error handling
    - Logging

    Subclasses should implement the _make_request method.
    """

    def __init__(self, max_retries: int = 3):
        """
        Initialize the API client.

        Args:
            max_retries (int): Maximum number of retries for failed requests
        """
        self.max_retries = max_retries

    def call_with_retry(self, *args, **kwargs) -> Tuple[bool, Any]:
        """
        Call an API with retry logic.

        Args:
            *args: Arguments to pass to the _make_request method
            **kwargs: Keyword arguments to pass to the _make_request method

        Returns:
            tuple: (success, response_or_error)
                - success (bool): True if the API call was successful, False otherwise
                - response_or_error (Any): The API response if successful, error message otherwise
        """
        retry_count = 0

        while retry_count < self.max_retries:
            try:
                response = self._make_request(*args, **kwargs)
                return True, response
            except RetryableAPIError as e:
                retry_count += 1
                logger.warning(
                    f"{self.__class__.__name__} error (attempt {retry_count}/{self.max_retries}): {str(e)}"
                )
                if retry_count >= self.max_retries:
                    error_message = f"Failed after {self.max_retries} attempts: {str(e)}"
                    return False, error_message
            except APIClientError as e:
                # Non-retryable error
                error_message = f"API error: {str(e)}"
                logger.error(error_message)
                return False, error_message
            except Exception as e:
                # Unexpected error
                error_message = f"Unexpected error: {str(e)}"
                logger.error(error_message)
                return False, error_message

        # This should never be reached, but just in case
        return False, "Unknown error occurred"

    def _make_request(self, *args, **kwargs) -> Any:
        """
        Make the actual API request.

        This method should be implemented by subclasses.

        Args:
            *args: Arguments for the API request
            **kwargs: Keyword arguments for the API request

        Returns:
            Any: The API response

        Raises:
            APIClientError: If the API request fails
            RetryableAPIError: If the API request fails but can be retried
        """
        raise NotImplementedError("Subclasses must implement _make_request")

class OpenAIClient(APIClient):
    """
    Client for the OpenAI API.

    This class provides methods for calling the OpenAI API with retry logic.
    """

    def __init__(self, api_key: Optional[str] = None, max_retries: int = 3):
        """
        Initialize the OpenAI client.

        Args:
            api_key (str, optional): OpenAI API key. If not provided, will use OPENAI_API_KEY from environment
            max_retries (int): Maximum number of retries for failed requests
        """
        super().__init__(max_retries)
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')

        # Import here to avoid circular imports
        from openai import OpenAI
        from openai._exceptions import OpenAIError

        self.OpenAIError = OpenAIError
        
        # Initialize the client with just the API key
        # The proxies parameter is no longer supported in newer versions of the openai package
        self.client = OpenAI(api_key=self.api_key)

    def get_ai_parameters(self) -> Dict[str, Any]:
        """
        Get AI parameters from settings.

        Returns:
            dict: AI parameters for the OpenAI API
        """
        return getattr(settings, 'AI_PARAMETERS', {
            'model': 'gpt-4o-2024-08-06',
            'max_tokens': 100,
            'temperature': 0.7,
            'top_p': 1.0,
            'frequency_penalty': 0.0,
            'presence_penalty': 0.0
        })

    def chat_completion(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        Call the OpenAI chat completion API.

        Args:
            messages (list): Messages formatted for the OpenAI API
            **kwargs: Additional parameters to override the default AI parameters

        Returns:
            tuple: (success, response_or_error)
                - success (bool): True if the API call was successful, False otherwise
                - response_or_error (str): The AI response if successful, error message otherwise
        """
        return self.call_with_retry(messages, **kwargs)

    def moderate_content(self, text: str) -> Tuple[bool, Any]:
        """
        Call the OpenAI moderation API to check content for policy violations.

        Args:
            text (str): The text to moderate

        Returns:
            tuple: (success, response_or_error)
                - success (bool): True if the API call was successful, False otherwise
                - response_or_error (Any): The moderation response if successful, error message otherwise
        """
        return self.call_with_retry(text, is_moderation=True)

    def _make_request(self, input_data: Any, **kwargs) -> Any:
        """
        Make a request to the OpenAI API.

        Args:
            input_data: The input data for the API request (messages for chat completion, text for moderation)
            **kwargs: Additional parameters for the API request

        Returns:
            Any: The API response

        Raises:
            RetryableAPIError: If the API request fails but can be retried
            APIClientError: If the API request fails and cannot be retried
        """
        try:
            # Check if this is a moderation request
            is_moderation = kwargs.pop('is_moderation', False)

            if is_moderation:
                # For moderation API
                text = input_data
                response = self.client.moderations.create(input=text)
                return response
            else:
                # For chat completion API
                messages = input_data

                # Get default parameters and update with any overrides
                ai_parameters = self.get_ai_parameters()
                ai_parameters.update(kwargs)

                response = self.client.chat.completions.create(
                    model=ai_parameters.get('model', 'gpt-4o-2024-08-06'),
                    messages=messages,
                    max_tokens=ai_parameters.get('max_tokens', 100),
                    temperature=ai_parameters.get('temperature', 0.7),
                    top_p=ai_parameters.get('top_p', 1.0),
                    frequency_penalty=ai_parameters.get('frequency_penalty', 0.0),
                    presence_penalty=ai_parameters.get('presence_penalty', 0.0)
                )

                return response.choices[0].message.content
        except self.OpenAIError as e:
            # Most OpenAI errors are retryable (rate limits, temporary issues)
            raise RetryableAPIError(str(e))
        except Exception as e:
            # Other exceptions are not retryable
            raise APIClientError(str(e))

# Create a singleton instance for easy import
openai_client = OpenAIClient()
