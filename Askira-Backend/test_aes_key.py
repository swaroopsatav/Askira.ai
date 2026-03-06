import os
import sys

# Add the project directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the get_aes_key function
from users.utils import get_aes_key

# Call the function multiple times to see if the warning is printed multiple times
print("First call:")
key1 = get_aes_key()
print(f"Key1 type: {type(key1)}, length: {len(key1)}")

print("\nSecond call:")
key2 = get_aes_key()
print(f"Key2 type: {type(key2)}, length: {len(key2)}")

# Check if the keys are the same
print("\nAre the keys the same object?", key1 is key2)
print("Are the keys equal?", key1 == key2)