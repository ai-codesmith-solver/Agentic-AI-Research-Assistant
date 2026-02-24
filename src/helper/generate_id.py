import uuid

def generate_thread_id():
    """
    Generate a unique thread ID using UUID4.

    Returns:
        str: A unique thread ID as a string.
    """
    return str(uuid.uuid4())