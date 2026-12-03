"""Verify the six polygon pairs and the area bounds using exact rational arithmetic."""

from fractions import Fraction as F
from itertools import combinations

HEIGHT = F(1, 2000)


def point(x, v):
    """Use display coordinates (x,v), representing the physical point (x,hv)."""
    return F(x), F(v)


O, A, B = point(0, 0), point(1, 0), point(0, 1)
L, M, N, U, V = [point(0, v) for v in ("1/4", "1/3", "1/2", "2/3", "3/4")]
P, Q, R = [point(x, v) for x, v in (("2/3", "1/3"), ("1/2", "1/2"), ("1/3", "2/3"))]
SOURCE = (O, A, B)
TARGET = (O, point(3, -1), point(4, -1))
SOURCE_PIECES = (
    (A, M, L),
    (U, Q, R, V),
    (Q, U, N, P),
    (M, A, P, N),
    (B, V, R),
    (O, A, L),
)
# Each motion is z -> sign*z + t in display coordinates and in physical
# coordinates after the same vertical scaling has been applied to t.
MOVES = ((-1, 1, 0), (1, 1, -1), (-1, 2, 0), (1, 2, -1), (-1, 3, 0), (1, 3, -1))


def check(condition, error):
    if not condition:
        raise ValueError(error)


def move(vertices, motion):
    sign, dx, dv = motion
    check(sign in (-1, 1), "unexpected motion")
    return tuple((sign * x + dx, sign * v + dv) for x, v in vertices)


TARGET_PIECES = tuple(move(piece, motion) for piece, motion in zip(SOURCE_PIECES, MOVES, strict=True))


def edges(poly):
    return zip(poly, poly[1:] + poly[:1])


def cross(a, b, v):
    return (b[0] - a[0]) * (v[1] - a[1]) - (b[1] - a[1]) * (v[0] - a[0])


def counterclockwise(poly):
    turns = [cross(a, b, v) for a, b in edges(poly) for v in poly if v not in (a, b)]
    check(turns and len(set(poly)) == len(poly), "degenerate polygon")
    if all(t < 0 for t in turns):
        return poly[::-1]
    check(all(t > 0 for t in turns), "polygon is not strictly convex")
    return poly


def area(poly):
    return HEIGHT * abs(sum(x * w - v * u for (x, v), (u, w) in edges(poly))) / 2


def clip(poly, a, b):
    """Intersect a convex polygon with the closed half-plane to the left of ab."""
    result = []
    for p, q in edges(poly):
        start, end = cross(a, b, p), cross(a, b, q)
        if start >= 0:
            result.append(p)
        if start * end < 0:
            t = start / (start - end)
            result.append(tuple(x + t * (y - x) for x, y in zip(p, q)))
    return result


def squared_length(p, q):
    return (p[0] - q[0]) ** 2 + (HEIGHT * (p[1] - q[1])) ** 2


def verify_tiling(board, pieces):
    boundary = counterclockwise(board)
    shapes = tuple(map(counterclockwise, pieces))
    for shape in shapes:
        check(all(cross(a, b, v) >= 0 for a, b in edges(boundary) for v in shape),
              "a piece extends outside its triangle")
    for first, second in combinations(shapes, 2):
        overlap = first
        for a, b in edges(second):
            overlap = clip(overlap, a, b)
        check(area(overlap) == 0, "positive-area intersection between two pieces")
    areas = tuple(map(area, shapes))
    check(sum(areas) == area(board) == HEIGHT / 2, "the pieces do not fill the triangle")
    return areas


def verify_upper_bound():
    source_areas = verify_tiling(SOURCE, SOURCE_PIECES)
    target_areas = verify_tiling(TARGET, TARGET_PIECES)
    expected = (F(1, 24), F(1, 24), F(1, 12), F(1, 6), F(1, 24), F(1, 8))
    check(tuple(a / HEIGHT for a in source_areas) == expected, "unexpected piece areas")
    check(target_areas == source_areas, "area changed during reassembly")
    for original, moved in zip(SOURCE_PIECES, TARGET_PIECES, strict=True):
        for i, j in combinations(range(len(original)), 2):
            check(squared_length(original[i], original[j]) == squared_length(moved[i], moved[j]),
                  "physical distance changed during reassembly")
    print("Six matching pieces tile both triangles. Area of each triangle:", HEIGHT / 2)


def source_strip_area(width):
    strip = clip(counterclockwise(SOURCE), point(width, 0), point(width, 1))
    return area(strip)


def target_height(x):
    """Compute the normalized target height directly from edge intersections."""
    levels = []
    for (a, y), (b, v) in edges(TARGET):
        if min(a, b) <= x <= max(a, b):
            levels.append(y + (x - a) * (v - y) / (b - a))
    return max(levels) - min(levels)


def verify_lower_bound():
    # Target thickness is piecewise affine, with breakpoints at vertex abscissae.
    peak = F(1, 4)
    check(sorted(x for x, _ in TARGET) == [0, 3, 4], "target abscissae changed")
    check([target_height(x) for x in (0, 3, 4)] == [0, peak, 0], "target thickness changed")
    diameter_bound = F("1.00001")
    diameter_sq = max(squared_length(p, q) for p, q in combinations(SOURCE, 2))
    check(diameter_sq < diameter_bound ** 2, "source diameter bound")

    narrow, narrow_span = F(".01"), F(".01002")
    check(narrow ** 2 + HEIGHT ** 2 < narrow_span ** 2, "narrow strip diameter bound")
    narrow_area = source_strip_area(narrow) / HEIGHT
    check(narrow_area == F(".00995"), "narrow strip area")

    # Sort the five target pieces by their leftmost x. The first two have
    # rightmost x <= D, 2D, so their normalized heights are <= D/12, 2D/12.
    first_two_height = diameter_bound / 4
    height_floor = F(".243")
    check(narrow_area / narrow_span - first_two_height - 2 * peak > height_floor,
          "the narrow strip does not force each of the last three portions to reach the peak zone")
    left, right = F("2.916"), F("3.028")
    check(left == 12 * height_floor and right == 4 - 4 * height_floor, "peak zone bounds")

    wide, wide_span = F(1, 4), F(".251")
    check(wide ** 2 + HEIGHT ** 2 < wide_span ** 2, "wide strip diameter bound")
    wide_area = source_strip_area(wide) / HEIGHT
    check(wide_area == F(7, 32), "wide strip area")
    combined_span = right - left + 2 * wide_span
    check(combined_span == F(".614"), "combined horizontal span of the last three portions")
    capacity = wide_span * first_two_height + combined_span * peak
    check(capacity < F(".216251") < wide_area, "wide strip fits within the estimated capacity")
    print("Wide strip area / h:", wide_area)
    print("Five-piece upper bound on its area / h:", capacity)


if __name__ == "__main__":
    verify_upper_bound()
    verify_lower_bound()

