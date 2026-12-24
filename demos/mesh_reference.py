"""Compare polygon contact distances with a fitted diameter on synthetic data.

Sample the midpoint of each edge of a regular inscribed polygon. Each sample
lies on its edge, yet all lie inside the nominal circle. Run this file to
print the measurements as CSV. All geometry uses millimetres.
"""

from math import cos, fsum, hypot, sin, sqrt, tau


RADIUS_MM = 10.0
Point = tuple[float, float]


def segment_distance(point: Point, start: Point, end: Point) -> float:
    """Project onto the edge and clamp the projection to its endpoints."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    px, py = point[0] - start[0], point[1] - start[1]
    length_sq = dx * dx + dy * dy
    if length_sq == 0:
        return hypot(px, py)
    t = (px * dx + py * dy) / length_sq
    t = min(1.0, max(0.0, t))
    return hypot(px - t * dx, py - t * dy)


def fit_diameter(points: list[Point]) -> float:
    """Fit a circle by algebraic least squares with a free center."""
    count = len(points)
    if count < 3:
        raise ValueError("A circle requires at least three points.")
    mean_x = fsum(x for x, y in points) / count
    mean_y = fsum(y for x, y in points) / count
    centered = [(x - mean_x, y - mean_y) for x, y in points]

    # Fit x² + y² = 2ax + 2by + c. Centering makes c the mean of x² + y²
    # and leaves a 2-by-2 linear system for the center offset (a, b).
    xx = fsum(x * x for x, y in centered)
    xy = fsum(x * y for x, y in centered)
    yy = fsum(y * y for x, y in centered)
    xq = fsum(x * (x * x + y * y) for x, y in centered)
    yq = fsum(y * (x * x + y * y) for x, y in centered)
    det = xx * yy - xy * xy
    if det <= 0:
        raise ValueError("The points must span a plane.")
    a = (yy * xq - xy * yq) / (2 * det)
    b = (xx * yq - xy * xq) / (2 * det)
    c = (xx + yy) / count
    return 2 * sqrt(a * a + b * b + c)


def measure(sides: int) -> tuple[float, float]:
    """Return the maximum distance to a sample's own edge and the fitted diameter."""
    if sides < 3:
        raise ValueError("A polygon requires at least three sides.")
    angles = [tau * i / sides for i in range(sides)]
    vertices = [(RADIUS_MM * cos(t), RADIUS_MM * sin(t)) for t in angles]
    samples = []
    distances = []
    for start, end in zip(vertices, vertices[1:] + vertices[:1]):
        point = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        samples.append(point)
        distances.append(segment_distance(point, start, end))
    return max(distances), fit_diameter(samples)


if __name__ == "__main__":
    print("sides,max_segment_distance_mm,fitted_diameter_mm,diameter_error_um")
    for n in (12, 24, 48, 96):
        distance_mm, diameter_mm = measure(n)
        error_um = 1000 * (diameter_mm - 2 * RADIUS_MM)
        print(f"{n},{distance_mm:.6f},{diameter_mm:.6f},{error_um:.3f}")
