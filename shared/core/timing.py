def validate_interval(start, end):
    """Validate a narration interval in seconds."""
    if not 0 <= start < end:
        raise ValueError("Expected 0 <= start < end")
    return end - start
