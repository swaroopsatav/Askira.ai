from django.test import TestCase
from django.core.files.base import ContentFile
from core.utils.file_handlers import (
    TempFileHandler,
    save_buffer_to_model_field,
    save_file_to_model_field,
)
from unittest.mock import patch, MagicMock, mock_open
from io import BytesIO
import os
import tempfile

class FileHandlersTestCase(TestCase):
    """Test cases for file handling utilities."""

    def test_temp_file_handler_context_manager(self):
        """Test that TempFileHandler works as a context manager."""
        with TempFileHandler(suffix='.txt') as temp_file:
            # Write some data to the file
            temp_file.write(b'test data')
            temp_file.flush()
            
            # Check that the file exists and has the correct content
            with open(temp_file.name, 'rb') as f:
                content = f.read()
                self.assertEqual(content, b'test data')
                
            # Store the filename for checking after the context manager exits
            filename = temp_file.name
            
        # After the context manager exits, the file should be deleted
        self.assertFalse(os.path.exists(filename))
        
    def test_temp_file_handler_no_delete(self):
        """Test that TempFileHandler can keep files when requested."""
        with TempFileHandler(suffix='.txt', delete=False) as temp_file:
            # Write some data to the file
            temp_file.write(b'test data')
            temp_file.flush()
            
            # Store the filename for checking after the context manager exits
            filename = temp_file.name
            
        try:
            # After the context manager exits, the file should still exist
            self.assertTrue(os.path.exists(filename))
            
            # Check the content
            with open(filename, 'rb') as f:
                content = f.read()
                self.assertEqual(content, b'test data')
        finally:
            # Clean up the file
            if os.path.exists(filename):
                os.unlink(filename)
                
    def test_save_buffer_to_model_field(self):
        """Test that save_buffer_to_model_field saves buffer content to a model field."""
        # Create a mock model instance with a file field
        model_instance = MagicMock()
        file_field = MagicMock()
        setattr(model_instance, 'file_field', file_field)
        
        # Create a buffer with some data
        buffer = BytesIO(b'test data')
        
        # Call the function
        result = save_buffer_to_model_field(buffer, model_instance, 'file_field', 'test.txt')
        
        # Check that the function returned True
        self.assertTrue(result)
        
        # Check that the file field's save method was called with the correct arguments
        file_field.save.assert_called_once()
        args, kwargs = file_field.save.call_args
        self.assertEqual(args[0], 'test.txt')
        self.assertIsInstance(args[1], ContentFile)
        
        # Check that the model was saved
        self.assertTrue(kwargs.get('save', False))
        
    def test_save_buffer_to_model_field_error(self):
        """Test that save_buffer_to_model_field handles errors."""
        # Create a mock model instance with a file field that raises an exception
        model_instance = MagicMock()
        file_field = MagicMock()
        file_field.save.side_effect = Exception("Test error")
        setattr(model_instance, 'file_field', file_field)
        
        # Create a buffer with some data
        buffer = BytesIO(b'test data')
        
        # Call the function
        with patch('core.utils.file_handlers.logger') as mock_logger:
            result = save_buffer_to_model_field(buffer, model_instance, 'file_field', 'test.txt')
            
            # Check that the function returned False
            self.assertFalse(result)
            
            # Check that the error was logged
            mock_logger.error.assert_called_once()
            args, kwargs = mock_logger.error.call_args
            self.assertIn("Failed to save buffer", args[0])
            self.assertIn("Test error", args[0])
            
    def test_save_file_to_model_field(self):
        """Test that save_file_to_model_field saves file content to a model field."""
        # Create a mock model instance with a file field
        model_instance = MagicMock()
        file_field = MagicMock()
        setattr(model_instance, 'file_field', file_field)
        
        # Create a temporary file with some data
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_file.write(b'test data')
            temp_file.flush()
            file_path = temp_file.name
            
        try:
            # Call the function
            with patch('builtins.open', mock_open(read_data=b'test data')):
                result = save_file_to_model_field(file_path, model_instance, 'file_field')
                
                # Check that the function returned True
                self.assertTrue(result)
                
                # Check that the file field's save method was called with the correct arguments
                file_field.save.assert_called_once()
                args, kwargs = file_field.save.call_args
                self.assertEqual(args[0], os.path.basename(file_path))
                self.assertIsInstance(args[1], ContentFile)
                
                # Check that the model was saved
                self.assertTrue(kwargs.get('save', False))
        finally:
            # Clean up the file
            if os.path.exists(file_path):
                os.unlink(file_path)
                
    def test_save_file_to_model_field_custom_filename(self):
        """Test that save_file_to_model_field uses custom filename when provided."""
        # Create a mock model instance with a file field
        model_instance = MagicMock()
        file_field = MagicMock()
        setattr(model_instance, 'file_field', file_field)
        
        # Create a temporary file with some data
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_file.write(b'test data')
            temp_file.flush()
            file_path = temp_file.name
            
        try:
            # Call the function with a custom filename
            with patch('builtins.open', mock_open(read_data=b'test data')):
                result = save_file_to_model_field(file_path, model_instance, 'file_field', 'custom.txt')
                
                # Check that the function returned True
                self.assertTrue(result)
                
                # Check that the file field's save method was called with the custom filename
                file_field.save.assert_called_once()
                args, kwargs = file_field.save.call_args
                self.assertEqual(args[0], 'custom.txt')
        finally:
            # Clean up the file
            if os.path.exists(file_path):
                os.unlink(file_path)
                
    def test_save_file_to_model_field_error(self):
        """Test that save_file_to_model_field handles errors."""
        # Create a mock model instance with a file field that raises an exception
        model_instance = MagicMock()
        file_field = MagicMock()
        file_field.save.side_effect = Exception("Test error")
        setattr(model_instance, 'file_field', file_field)
        
        # Create a temporary file with some data
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_file.write(b'test data')
            temp_file.flush()
            file_path = temp_file.name
            
        try:
            # Call the function
            with patch('builtins.open', mock_open(read_data=b'test data')):
                with patch('core.utils.file_handlers.logger') as mock_logger:
                    result = save_file_to_model_field(file_path, model_instance, 'file_field')
                    
                    # Check that the function returned False
                    self.assertFalse(result)
                    
                    # Check that the error was logged
                    mock_logger.error.assert_called_once()
                    args, kwargs = mock_logger.error.call_args
                    self.assertIn("Failed to save file", args[0])
                    self.assertIn("Test error", args[0])
        finally:
            # Clean up the file
            if os.path.exists(file_path):
                os.unlink(file_path)