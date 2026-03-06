"""
Encryption utilities.

This module provides utilities for encrypting and decrypting sensitive data
using AES encryption with support for key rotation and versioning.

This implementation can be replaced with a dedicated encryption service in the future.
"""

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.padding import PKCS7
from cryptography.hazmat.backends import default_backend
import base64
import os
import hashlib
import logging
import struct
from django.conf import settings
from .key_manager import key_manager

# Set up logging
logger = logging.getLogger(__name__)

# Global variables to track if warning was printed
_WARNING_PRINTED = False


def get_aes_key(version=None):
    """
    Retrieves the AES encryption key, optionally for a specific version.

    This function gets the AES key from the key manager, which handles
    key versioning, rotation, and secure storage.

    Args:
        version (int, optional): The version of the key to retrieve.
            If None, the current key version is used.

    Returns:
        tuple: A tuple containing:
            - key (bytes): The AES encryption key as a 32-byte value
            - version (int): The version of the key

    Security Note:
        In production environments, always set the appropriate AES_SECRET_KEY_V{version}
        environment variables which will be loaded by the key manager.
    """
    global _WARNING_PRINTED

    try:
        if version is not None:
            # Get a specific key version
            key = key_manager.get_key_by_version(version)
            return key, version
        else:
            # Get the current key version
            return key_manager.get_current_key()
    except ValueError as e:
        # If key retrieval fails, generate a temporary key for development
        if not _WARNING_PRINTED:
            import warnings
            warnings.warn(
                "AES encryption key not properly set. Using a temporary key for development only. "
                "Set AES_SECRET_KEY or AES_SECRET_KEY_V{version} in environment variables for production.",
                UserWarning
            )
            logger.warning(
                "AES encryption key not properly set. Using a temporary key for development only. "
                "This is not secure for production use."
            )
            _WARNING_PRINTED = True

        # Generate a secure random key of the correct length
        import secrets
        temp_key = secrets.token_bytes(32)
        return temp_key, 0  # Version 0 indicates a temporary key


def get_cipher(key=None, version=None, iv=None):
    """
    Creates a new AES cipher object with a random initialization vector (IV).

    This function creates a cipher object using AES in CBC mode with a randomly
    generated 16-byte initialization vector. The cipher can be used for both
    encryption and decryption operations.

    Args:
        key (bytes, optional): The encryption key to use. If None, the key is
            retrieved using get_aes_key().
        version (int, optional): The version of the key to use. If None, the
            current key version is used.
        iv (bytes, optional): The initialization vector to use. If None, a
            random IV is generated.

    Returns:
        tuple: A tuple containing:
            - cipher (Cipher): The AES cipher object
            - iv (bytes): The 16-byte initialization vector used for this cipher
            - key_version (int): The version of the key used

    Security Note:
        The initialization vector (IV) must be stored alongside the encrypted data
        to allow for decryption. It does not need to be kept secret but must be
        preserved exactly as generated.
    """
    # Generate a random IV if none is provided
    if iv is None:
        iv = os.urandom(16)  # Initialization vector

    # Get the AES key if none is provided
    if key is None:
        key, key_version = get_aes_key(version)
    else:
        key_version = version if version is not None else key_manager.get_current_key_version()

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    return cipher, iv, key_version


def encrypt(data):
    """
    Encrypts a string using AES encryption in CBC mode with PKCS7 padding.

    This function takes a string, encrypts it using AES-256 in CBC mode,
    and returns the result as a base64-encoded string. The key version and
    initialization vector (IV) are prepended to the encrypted data before encoding.

    Args:
        data (str): The string data to encrypt. If None or empty, returns None.

    Returns:
        str or None: A base64-encoded string containing the key version, IV, and encrypted data,
                    or None if the input was None or empty.

    Process:
        1. Generate a new cipher with random IV
        2. Apply PKCS7 padding to the input data
        3. Encrypt the padded data
        4. Combine the key version, IV, and encrypted data
        5. Encode the result as base64

    Raises:
        ValueError: If the input data is not a string.
        Exception: If any other error occurs during encryption.

    Security Note:
        The returned string contains the key version, IV, and encrypted data.
        This is secure as the key version and IV don't need to be kept secret,
        but they must be preserved for decryption.
    """
    if not data:
        return None

    try:
        # Validate input type
        if not isinstance(data, str):
            raise ValueError("Input data must be a string")

        # Generate a new cipher with random IV
        cipher, iv, key_version = get_cipher()

        # Apply PKCS7 padding to the input data
        padder = PKCS7(algorithms.AES.block_size).padder()
        padded_data = padder.update(data.encode("utf-8")) + padder.finalize()

        # Encrypt the padded data
        encryptor = cipher.encryptor()
        encrypted_data = encryptor.update(padded_data) + encryptor.finalize()

        # Pack the key version as a 4-byte integer
        version_bytes = struct.pack('>I', key_version)

        # Combine the version, IV, and encrypted data and encode in base64
        return base64.b64encode(version_bytes + iv + encrypted_data).decode("utf-8")
    except ValueError as e:
        # Re-raise ValueError with more context
        raise ValueError(f"Encryption failed: {str(e)}")
    except Exception as e:
        # Catch any other exceptions and provide a generic error message
        raise Exception(f"An error occurred during encryption: {str(e)}")


def decrypt(encrypted_data):
    """
    Decrypts a string that was encrypted using the encrypt() function.

    This function takes a base64-encoded string containing the key version, IV,
    and encrypted data (as produced by encrypt()), decrypts it using AES-256 in
    CBC mode, and returns the original string.

    Args:
        encrypted_data (str): The base64-encoded string containing the key version,
                             IV, and encrypted data. If None or empty, returns None.

    Returns:
        str or None: The decrypted string, or None if the input was None or empty.

    Process:
        1. Decode the base64 input
        2. Extract the key version (first 4 bytes)
        3. Extract the IV (next 16 bytes)
        4. Get the appropriate key for the version
        5. Create a cipher using the extracted IV and key
        6. Decrypt the data
        7. Remove PKCS7 padding
        8. Decode the result to UTF-8

    Raises:
        ValueError: If the encrypted data is invalid, corrupted, or was encrypted
                   with a key that is no longer available.
        Exception: If any other error occurs during decryption.

    Security Note:
        This function expects the encrypted data to be in the format produced by
        the encrypt() function, with the key version and IV prepended to the actual encrypted data.
    """
    if not encrypted_data:
        return None

    try:
        # Decode the base64 input
        encrypted_bytes = base64.b64decode(encrypted_data)

        # Check if the data might be in the old format (without version)
        if len(encrypted_bytes) < 20:  # 4 bytes for version + 16 bytes for IV
            # Try to decrypt using the old format (IV only, no version)
            if len(encrypted_bytes) < 16:
                raise ValueError("Encrypted data is too short to contain an IV")

            # Extract the IV (first 16 bytes)
            iv = encrypted_bytes[:16]

            # Get the current key
            key, _ = get_aes_key()

            # Create a cipher using the extracted IV
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())

            # Decrypt the data
            decryptor = cipher.decryptor()
            padded_data = decryptor.update(encrypted_bytes[16:]) + decryptor.finalize()
        else:
            # Extract the key version (first 4 bytes)
            version_bytes = encrypted_bytes[:4]
            key_version = struct.unpack('>I', version_bytes)[0]

            # Extract the IV (next 16 bytes)
            iv = encrypted_bytes[4:20]

            # Get the key for this version
            key, _ = get_aes_key(key_version)

            # Create a cipher using the extracted IV and key
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())

            # Decrypt the data
            decryptor = cipher.decryptor()
            padded_data = decryptor.update(encrypted_bytes[20:]) + decryptor.finalize()

        # Remove PKCS7 padding
        unpadder = PKCS7(algorithms.AES.block_size).unpadder()
        data = unpadder.update(padded_data) + unpadder.finalize()

        # Decode the result to UTF-8
        return data.decode("utf-8")
    except ValueError as e:
        # Re-raise ValueError with more context
        raise ValueError(f"Decryption failed: {str(e)}")
    except Exception as e:
        # Catch any other exceptions and provide a generic error message
        raise Exception(f"An error occurred during decryption: {str(e)}")
