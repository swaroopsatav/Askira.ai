"""
Key management utilities for encryption.

This module provides utilities for managing encryption keys, including key rotation,
versioning, and secure key storage.
"""

import os
import base64
import hashlib
import logging
import secrets
import time
from datetime import datetime, timedelta
from django.conf import settings
from django.core.cache import cache

# Set up logging
logger = logging.getLogger(__name__)

# Cache keys
CURRENT_KEY_VERSION_CACHE_KEY = 'encryption_current_key_version'
KEY_CACHE_PREFIX = 'encryption_key_v'

# Default key rotation period (90 days)
DEFAULT_KEY_ROTATION_PERIOD = 90

class KeyManager:
    """
    Manages encryption keys, including key rotation and versioning.
    
    This class provides methods for retrieving the current encryption key,
    rotating keys, and managing key versions.
    """
    
    @staticmethod
    def get_key_by_version(version):
        """
        Retrieves an encryption key by its version.
        
        Args:
            version (int): The version of the key to retrieve.
            
        Returns:
            bytes: The encryption key as a 32-byte value.
            
        Raises:
            ValueError: If the key for the specified version cannot be found.
        """
        # Try to get the key from cache first
        cache_key = f"{KEY_CACHE_PREFIX}{version}"
        key = cache.get(cache_key)
        
        if key:
            return key
        
        # If not in cache, try to get from environment or settings
        env_key = f"AES_SECRET_KEY_V{version}"
        key_str = os.environ.get(env_key)
        
        if not key_str:
            # Try to get from Django settings
            try:
                key_str = getattr(settings, f"AES_SECRET_KEY_V{version}", None)
            except AttributeError:
                pass
                
        if not key_str:
            # For version 1, fall back to the original AES_SECRET_KEY
            if version == 1:
                try:
                    key_str = settings.AES_SECRET_KEY
                except AttributeError:
                    key_str = os.environ.get('AES_SECRET_KEY')
            
            if not key_str:
                raise ValueError(f"Encryption key for version {version} not found")
        
        # Hash the key to ensure it's the correct size (32 bytes) for AES-256
        key = hashlib.sha256(key_str.encode('utf-8')).digest()
        
        # Cache the key for future use (expire after 1 hour for security)
        cache.set(cache_key, key, 3600)
        
        return key
    
    @staticmethod
    def get_current_key_version():
        """
        Gets the current encryption key version.
        
        Returns:
            int: The current key version.
        """
        # Try to get from cache first
        version = cache.get(CURRENT_KEY_VERSION_CACHE_KEY)
        
        if version is not None:
            return version
        
        # If not in cache, try to get from environment or settings
        try:
            version = int(os.environ.get('AES_CURRENT_KEY_VERSION', '1'))
        except (ValueError, TypeError):
            try:
                version = getattr(settings, 'AES_CURRENT_KEY_VERSION', 1)
            except AttributeError:
                version = 1
        
        # Cache the version for future use (expire after 1 hour)
        cache.set(CURRENT_KEY_VERSION_CACHE_KEY, version, 3600)
        
        return version
    
    @staticmethod
    def get_current_key():
        """
        Gets the current encryption key.
        
        Returns:
            tuple: A tuple containing:
                - key (bytes): The current encryption key
                - version (int): The version of the key
        """
        version = KeyManager.get_current_key_version()
        key = KeyManager.get_key_by_version(version)
        return key, version
    
    @staticmethod
    def rotate_key():
        """
        Rotates the encryption key by generating a new key and incrementing the version.
        
        This should be called periodically (e.g., every 90 days) to maintain security.
        
        Returns:
            tuple: A tuple containing:
                - new_key (bytes): The newly generated key
                - new_version (int): The new key version
        """
        current_version = KeyManager.get_current_key_version()
        new_version = current_version + 1
        
        # Generate a new secure random key
        new_key_bytes = secrets.token_bytes(32)
        new_key_str = base64.b64encode(new_key_bytes).decode('utf-8')
        
        # Log the key rotation (but not the key itself)
        logger.info(f"Rotating encryption key from version {current_version} to {new_version}")
        
        # In a production environment, the new key should be stored securely
        # (e.g., in a key management service, environment variable, etc.)
        # For this implementation, we'll just print instructions
        logger.info(
            f"IMPORTANT: Set the new key in your environment or settings:\n"
            f"Environment: AES_SECRET_KEY_V{new_version}={new_key_str}\n"
            f"Settings: AES_SECRET_KEY_V{new_version} = '{new_key_str}'\n"
            f"Then update the current version:\n"
            f"Environment: AES_CURRENT_KEY_VERSION={new_version}\n"
            f"Settings: AES_CURRENT_KEY_VERSION = {new_version}"
        )
        
        # Update the cache with the new version and key
        cache.set(CURRENT_KEY_VERSION_CACHE_KEY, new_version, 3600)
        cache.set(f"{KEY_CACHE_PREFIX}{new_version}", new_key_bytes, 3600)
        
        return new_key_bytes, new_version
    
    @staticmethod
    def should_rotate_key():
        """
        Checks if the current key should be rotated based on its age.
        
        Returns:
            bool: True if the key should be rotated, False otherwise.
        """
        # Get the key rotation period from settings or use default
        try:
            rotation_period = getattr(settings, 'AES_KEY_ROTATION_PERIOD', DEFAULT_KEY_ROTATION_PERIOD)
        except AttributeError:
            rotation_period = DEFAULT_KEY_ROTATION_PERIOD
        
        # Get the last rotation timestamp from settings or environment
        try:
            last_rotation_str = getattr(settings, 'AES_LAST_KEY_ROTATION', None)
        except AttributeError:
            last_rotation_str = os.environ.get('AES_LAST_KEY_ROTATION')
        
        if not last_rotation_str:
            # If no last rotation timestamp is found, assume the key should be rotated
            return True
        
        try:
            last_rotation = datetime.fromisoformat(last_rotation_str)
            next_rotation = last_rotation + timedelta(days=rotation_period)
            return datetime.now() >= next_rotation
        except (ValueError, TypeError):
            # If the timestamp is invalid, assume the key should be rotated
            return True

# Create a singleton instance for easy import
key_manager = KeyManager()