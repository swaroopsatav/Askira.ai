"""
File handling utilities for the Askira project.

This module provides utilities for handling file operations, including temporary files,
file generation, and file storage.
"""
import os
import tempfile
import logging
from io import BytesIO
from django.core.files.base import ContentFile

# Set up logging
logger = logging.getLogger(__name__)

class TempFileHandler:
    """
    Context manager for handling temporary files.
    
    This class provides a convenient way to work with temporary files,
    ensuring they are properly cleaned up after use.
    
    Example:
        with TempFileHandler(suffix='.pdf') as temp_file:
            # Write to temp_file
            temp_file.write(some_data)
            temp_file.flush()
            
            # Use the temporary file
            with open(temp_file.name, 'rb') as f:
                # Do something with the file
                pass
    """
    
    def __init__(self, suffix=None, prefix=None, dir=None, delete=True):
        """
        Initialize the temporary file handler.
        
        Args:
            suffix (str, optional): File suffix (e.g., '.pdf')
            prefix (str, optional): File prefix
            dir (str, optional): Directory to create the file in
            delete (bool, optional): Whether to delete the file on exit
        """
        self.suffix = suffix
        self.prefix = prefix
        self.dir = dir
        self.delete = delete
        self.temp_file = None
        self.name = None
        
    def __enter__(self):
        """Create and return a temporary file."""
        self.temp_file = tempfile.NamedTemporaryFile(
            suffix=self.suffix,
            prefix=self.prefix,
            dir=self.dir,
            delete=False
        )
        self.name = self.temp_file.name
        return self.temp_file
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Close and optionally delete the temporary file."""
        if self.temp_file:
            self.temp_file.close()
            
        if self.delete and self.name and os.path.exists(self.name):
            try:
                os.unlink(self.name)
            except Exception as e:
                logger.error(f"Failed to delete temporary file {self.name}: {str(e)}")

def save_buffer_to_model_field(buffer, model_instance, field_name, filename):
    """
    Save a buffer (BytesIO, StringIO, etc.) to a model's file field.
    
    Args:
        buffer: The buffer containing the file data
        model_instance: The model instance to save to
        field_name (str): The name of the file field
        filename (str): The name to give the file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        buffer.seek(0)
        file_field = getattr(model_instance, field_name)
        file_field.save(filename, ContentFile(buffer.read()), save=True)
        return True
    except Exception as e:
        logger.error(f"Failed to save buffer to {model_instance.__class__.__name__}.{field_name}: {str(e)}")
        return False

def save_file_to_model_field(file_path, model_instance, field_name, filename=None):
    """
    Save a file to a model's file field.
    
    Args:
        file_path (str): Path to the file
        model_instance: The model instance to save to
        field_name (str): The name of the file field
        filename (str, optional): The name to give the file (defaults to the basename of file_path)
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        if filename is None:
            filename = os.path.basename(file_path)
            
        with open(file_path, 'rb') as f:
            file_field = getattr(model_instance, field_name)
            file_field.save(filename, ContentFile(f.read()), save=True)
        return True
    except Exception as e:
        logger.error(f"Failed to save file {file_path} to {model_instance.__class__.__name__}.{field_name}: {str(e)}")
        return False