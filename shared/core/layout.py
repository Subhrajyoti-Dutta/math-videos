def fit_inside(mobject, width, height):
    """Scale down to fit a bounding box, without stretching or enlarging."""
    if width <= 0 or height <= 0:
        raise ValueError("Bounds must be positive")
    factors = [1.0]
    if mobject.width > 0:
        factors.append(width / mobject.width)
    if mobject.height > 0:
        factors.append(height / mobject.height)
    return mobject.scale(min(factors))
