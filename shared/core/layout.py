"""Resolution-independent placement in fixed logical 16:9 scene units."""

FRAME_HEIGHT = 8.0
FRAME_WIDTH = FRAME_HEIGHT * 16 / 9


def normalized_point(x, y):
    """Top-left origin normalized canvas coordinates -> Manim scene coordinates."""
    if not 0 <= x <= 1 or not 0 <= y <= 1:
        raise ValueError("Normalized position must lie in the canvas")
    return ((x - .5) * FRAME_WIDTH, (.5 - y) * FRAME_HEIGHT, 0.0)


def place_in_box(mobject, center, max_size, margin=.05):
    """Fit without stretching and place at a normalized anchor center."""
    x, y = center
    w, h = max_size
    if not 0 <= margin < .5 or not (w > 0 and h > 0 and
            x-w/2 >= margin-1e-9 and x+w/2 <= 1-margin+1e-9 and
            y-h/2 >= margin-1e-9 and y+h/2 <= 1-margin+1e-9):
        raise ValueError("Anchor box exceeds canvas safe area")
    fit_inside(mobject, w * FRAME_WIDTH, h * FRAME_HEIGHT)
    return mobject.move_to(normalized_point(x, y))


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
