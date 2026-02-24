import uuid

def generate_thread_id():
    return uuid.uuid4()

id=generate_thread_id()
print(id)