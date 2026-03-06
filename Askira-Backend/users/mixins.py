from rest_framework.response import Response
from rest_framework import status
from .utils import api_response


class APIResponseMixin:
    """
    Mixin to provide consistent API responses for viewsets and generic views.
    """

    def list(self, request, *args, **kwargs):
        """
        List a queryset with standardized API response format.

        Overrides the default DRF list method to return responses in a consistent
        format using the api_response utility. Supports pagination if configured.

        Args:
            request: The HTTP request
            *args: Additional positional arguments 
            **kwargs: Additional keyword arguments

        Returns:
            Response: A standardized API response containing:
                - success: True
                - message: "Data retrieved successfully"
                - data: Serialized queryset data
                - meta: Pagination metadata (if paginated)
        """
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return api_response(
            data=serializer.data,
            message="Data retrieved successfully",
            request=request
        )

    def retrieve(self, request, *args, **kwargs):
        """
        Retrieve a single object with standardized API response format.

        Overrides the default DRF retrieve method to return responses in a consistent
        format using the api_response utility.

        Args:
            request: The HTTP request
            *args: Additional positional arguments
            **kwargs: Additional keyword arguments

        Returns:
            Response: A standardized API response containing:
                - success: True
                - message: "Data retrieved successfully"
                - data: Serialized object data
        """
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return api_response(
            data=serializer.data,
            message="Data retrieved successfully",
            request=request
        )

    def create(self, request, *args, **kwargs):
        """
        Create a new object with standardized API response format.

        Overrides the default DRF create method to return responses in a consistent
        format using the api_response utility. Returns a 201 Created status code
        on success.

        Args:
            request: The HTTP request containing the data for the new object
            *args: Additional positional arguments
            **kwargs: Additional keyword arguments

        Returns:
            Response: A standardized API response containing:
                - success: True
                - message: "Data created successfully"
                - data: Serialized data of the created object
                - status_code: 201 Created
        """
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            return api_response(
                data=serializer.data,
                message="Data created successfully",
                status_code=status.HTTP_201_CREATED,
                request=request
            )
        except Exception as e:
            return api_response(
                message=str(e),
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                request=request
            )

    def update(self, request, *args, **kwargs):
        """
        Update an existing object with standardized API response format.

        Overrides the default DRF update method to return responses in a consistent
        format using the api_response utility. Supports both full updates (PUT)
        and partial updates (PATCH) based on the 'partial' parameter.

        Args:
            request: The HTTP request containing the update data
            *args: Additional positional arguments
            **kwargs: Additional keyword arguments, including 'partial' which
                     determines if this is a partial update (PATCH) or full update (PUT)

        Returns:
            Response: A standardized API response containing:
                - success: True
                - message: "Data updated successfully"
                - data: Serialized data of the updated object
        """
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        try:
            serializer = self.get_serializer(instance, data=request.data, partial=partial)
            serializer.is_valid(raise_exception=True)
            self.perform_update(serializer)
            return api_response(
                data=serializer.data,
                message="Data updated successfully",
                request=request
            )
        except Exception as e:
            return api_response(
                message=str(e),
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                request=request
            )

    def destroy(self, request, *args, **kwargs):
        """
        Delete an object with standardized API response format.

        Overrides the default DRF destroy method to return responses in a consistent
        format using the api_response utility. Returns a 204 No Content status code
        on success.

        Args:
            request: The HTTP request
            *args: Additional positional arguments
            **kwargs: Additional keyword arguments

        Returns:
            Response: A standardized API response containing:
                - success: True
                - message: "Data deleted successfully"
                - status_code: 204 No Content
                - data: None (no data is returned for deletions)
        """
        try:
            instance = self.get_object()
            self.perform_destroy(instance)
            return api_response(
                message="Data deleted successfully",
                status_code=status.HTTP_204_NO_CONTENT,
                request=request
            )
        except Exception as e:
            return api_response(
                message=str(e),
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                request=request
            )

    def get_paginated_response(self, data):
        """
        Return a paginated style `Response` object for the given output data.
        """
        assert self.paginator is not None
        return self.paginator.get_paginated_response(data)
