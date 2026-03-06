"""
Encryption service for the Askira project.

This module provides a service-oriented interface for encryption operations,
making it easier to replace the implementation with a different encryption
service in the future if needed.
"""

import logging
from . import encryption
from .key_manager import key_manager

# Set up logging
logger = logging.getLogger(__name__)


class EncryptionService:
    """
    Service class for encryption operations.

    This class provides a service-oriented interface for encryption operations,
    currently using the AES encryption implementation in the encryption module.

    In the future, this could be replaced with a different implementation or
    a third-party encryption service without changing the interface.
    """

    @staticmethod
    def encrypt(data):
        """
        Encrypts a string using the current encryption implementation.

        Args:
            data (str): The string data to encrypt. If None or empty, returns None.

        Returns:
            str or None: The encrypted data, or None if the input was None or empty.

        Raises:
            ValueError: If the input data is not a string.
            Exception: If any other error occurs during encryption.
        """
        try:
            return encryption.encrypt(data)
        except Exception as e:
            logger.error(f"Encryption failed: {str(e)}")
            raise

    @staticmethod
    def decrypt(encrypted_data):
        """
        Decrypts a string using the current encryption implementation.

        Args:
            encrypted_data (str): The encrypted data to decrypt. If None or empty, returns None.

        Returns:
            str or None: The decrypted data, or None if the input was None or empty.

        Raises:
            ValueError: If the encrypted data is invalid or corrupted.
            Exception: If any other error occurs during decryption.
        """
        try:
            return encryption.decrypt(encrypted_data)
        except Exception as e:
            logger.error(f"Decryption failed: {str(e)}")
            raise

    @staticmethod
    def get_encryption_info():
        """
        Returns information about the current encryption implementation.

        This method can be used for debugging and auditing purposes.

        Returns:
            dict: A dictionary containing information about the encryption implementation.
        """
        current_version = key_manager.get_current_key_version()
        return {
            "algorithm": "AES-256-CBC",
            "padding": "PKCS7",
            "key_derivation": "SHA-256",
            "implementation": "cryptography.hazmat.primitives.ciphers",
            "key_version": current_version,
            "key_rotation_supported": True,
        }

    @staticmethod
    def rotate_encryption_key():
        """
        Rotates the encryption key by generating a new key and incrementing the version.

        This should be called periodically (e.g., every 90 days) to maintain security.

        Returns:
            int: The new key version.

        Note:
            After rotating the key, existing encrypted data can still be decrypted
            because the key version is stored with the encrypted data.
        """
        try:
            _, new_version = key_manager.rotate_key()
            logger.info(f"Encryption key rotated to version {new_version}")
            return new_version
        except Exception as e:
            logger.error(f"Key rotation failed: {str(e)}")
            raise

    @staticmethod
    def should_rotate_key():
        """
        Checks if the current encryption key should be rotated based on its age.

        Returns:
            bool: True if the key should be rotated, False otherwise.
        """
        return key_manager.should_rotate_key()

    @staticmethod
    def get_current_key_version():
        """
        Gets the current encryption key version.

        Returns:
            int: The current key version.
        """
        return key_manager.get_current_key_version()


# Create a singleton instance for easy import
encryption_service = EncryptionService()
