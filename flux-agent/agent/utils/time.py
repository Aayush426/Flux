from datetime import datetime, timezone


def utc_now() -> datetime:
    """Get current UTC time."""
    return datetime.now(timezone.utc)


def days_since(start_time: float) -> float:
    """Calculate days since a Unix timestamp."""
    now = utc_now().timestamp()
    seconds_diff = now - start_time
    return seconds_diff / 86400.0  # Convert to days
