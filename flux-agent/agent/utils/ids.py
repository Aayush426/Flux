import uuid


def generate_id(prefix: str = "") -> str:
    """Generate a unique ID."""
    if prefix:
        return f"{prefix}-{uuid.uuid4()}"
    return str(uuid.uuid4())
