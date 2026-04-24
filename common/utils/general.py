
import string
import random


def generate_id(prefix: str, length=9):
    chars = string.ascii_lowercase + string.digits
    random_part = ''.join(random.choices(chars, k=length))
    return f"{prefix}_{random_part}"