import tiktoken

def count_tokens(messages, model="gpt-4o-2024-08-06"):
    """
    Count the number of tokens in a list of messages.
    This is a copy of the SessionManager.count_tokens method for testing purposes.
    """
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        # Use cl100k_base encoding for newer models not directly supported
        encoding = tiktoken.get_encoding("cl100k_base")

    num_tokens = 0
    for message in messages:
        # Every message follows <im_start>{role/name}\n{content}<im_end>\n
        num_tokens += 4
        for key, value in message.items():
            if key in ["role", "content", "name"]:
                num_tokens += len(encoding.encode(value))
                if key == "name":  # If there's a name, the role is omitted
                    num_tokens -= 1  # Role is omitted
    num_tokens += 2  # Every reply is primed with <im_start>assistant
    return num_tokens

def test_token_limiting():
    """
    Test the token limiting functionality without Django setup.
    """
    print("Testing token limiting logic...")

    # Maximum number of tokens
    MAX_TOKENS = 4000

    # Create a system message
    system_message = {
        "role": "system",
        "content": "You are an AI assistant that helps users with their questions."
    }

    # Create a list of messages to exceed the token limit
    messages = []
    for i in range(100):  # This should be enough to exceed 4000 tokens
        content = f"This is test message {i}. " * 10  # Repeat to make it longer
        role = "user" if i % 2 == 0 else "assistant"
        messages.append({"role": role, "content": content})

    # Combine system message with user and assistant messages
    all_messages = [system_message] + messages

    # Check if the total token count exceeds the limit
    token_count = count_tokens(all_messages)
    print(f"Total messages: {len(all_messages)}")
    print(f"Token count before limiting: {token_count}")
    print(f"MAX_TOKENS limit: {MAX_TOKENS}")

    # If we're over the token limit, trim older messages while preserving context
    if token_count > MAX_TOKENS:
        print(f"Token count exceeds limit ({token_count} > {MAX_TOKENS}), trimming older messages")

        # Always keep the system message
        trimmed_messages = [system_message]
        remaining_messages = messages.copy()

        # Calculate tokens used by system message
        system_tokens = count_tokens([system_message])
        available_tokens = MAX_TOKENS - system_tokens

        # Keep the most recent messages that fit within the token limit
        # Process messages from newest to oldest
        for msg in reversed(remaining_messages):
            msg_tokens = count_tokens([msg])

            # If this message fits within our remaining token budget, keep it
            if msg_tokens <= available_tokens:
                # Insert at position 1 (after system message) to maintain chronological order
                trimmed_messages.insert(1, msg)
                available_tokens -= msg_tokens
            else:
                # If a message is too large, we've reached our limit
                break

        # If we had to trim messages, add a note to the system message
        if len(trimmed_messages) < len(all_messages):
            trimmed_count = len(messages) - (len(trimmed_messages) - 1)
            print(f"Trimmed {trimmed_count} older messages")

            # Add a note to the system message about trimmed history
            if trimmed_count > 0:
                system_message["content"] += f"\n\nNOTE: {trimmed_count} older messages have been trimmed from the conversation history due to token limits."

        # Check the token count after trimming
        final_token_count = count_tokens(trimmed_messages)
        print(f"Messages after trimming: {len(trimmed_messages)}")
        print(f"Token count after limiting: {final_token_count}")

        # Check if token count is within limit
        if final_token_count <= MAX_TOKENS:
            print("SUCCESS: Token count is within the limit!")
        else:
            print(f"ERROR: Token count ({final_token_count}) still exceeds the limit ({MAX_TOKENS})!")

        # Check if system message contains a note about trimmed messages
        if "NOTE:" in system_message["content"]:
            print("SUCCESS: System message contains a note about trimmed messages")
            print(f"Trimmed message note: {system_message['content'].split('NOTE:')[1]}")

        return final_token_count <= MAX_TOKENS
    else:
        print("Token count is already within the limit, no trimming needed")
        return True

if __name__ == "__main__":
    import sys
    success = test_token_limiting()
    sys.exit(0 if success else 1)
