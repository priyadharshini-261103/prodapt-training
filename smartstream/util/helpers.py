def clamp(value: int, min_val: int, max_val: int) -> int:
    return max(min_val, min(value, max_val))