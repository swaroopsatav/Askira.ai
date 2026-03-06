import os
import sys
import django
from django.conf import settings

# Set up Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.Askira.settings.dev')
django.setup()

from Askira.chats.session_manager import SessionManager

def test_token_limiting():
    """
    Test the token limiting functionality in SessionManager.
    """
    print("Testing token limiting in SessionManager...")

    # Initialize a new session
    session_data = SessionManager.initialize_session()
    session_id = session_data['session_id']
    print(f"Created new session with ID: {session_id}")

    # Add a large number of messages to exceed the token limit
    # Each message is about 50-100 tokens
    for i in range(100):  # This should be enough to exceed 4000 tokens
        content = f"This is test message {i}. " * 10  # Repeat to make it longer
        role = "user" if i % 2 == 0 else "assistant"
        SessionManager.add_message(session_id, role, content)

        # Print progress every 10 messages
        if i % 10 == 0:
            print(f"Added {i} messages to the session")

    print("Finished adding messages to the session")

    # Get messages for AI and check token count
    messages = SessionManager.get_messages_for_ai(session_id)
    token_count = SessionManager.count_tokens(messages)

    print(f"Total messages in session: {len(SessionManager.get_session(session_id)['messages'])}")
    print(f"Messages returned for AI: {len(messages)}")
    print(f"Token count: {token_count}")
    print(f"MAX_TOKENS limit: {SessionManager.MAX_TOKENS}")

    # Check if token count is within limit
    if token_count <= SessionManager.MAX_TOKENS:
        print("SUCCESS: Token count is within the limit!")
    else:
        print(f"ERROR: Token count ({token_count}) exceeds the limit ({SessionManager.MAX_TOKENS})!")

    # Check if system message contains a note about trimmed messages
    system_message = messages[0]
    if "NOTE:" in system_message["content"]:
        print("SUCCESS: System message contains a note about trimmed messages")
        print(f"Trimmed message note: {system_message['content'].split('NOTE:')[1]}")

    return token_count <= SessionManager.MAX_TOKENS

if __name__ == "__main__":
    success = test_token_limiting()
    sys.exit(0 if success else 1)
