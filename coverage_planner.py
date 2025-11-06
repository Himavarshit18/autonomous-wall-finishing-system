def _line_intersects_rect(p1, p2, rect):
    # rect: (rx, ry, rw, rh)
    rx, ry, rw, rh = rect
    x1, y1 = p1
    x2, y2 = p2
    # Four edges of the rectangle
    edges = [
        ((rx, ry), (rx+rw, ry)),
        ((rx+rw, ry), (rx+rw, ry+rh)),
        ((rx+rw, ry+rh), (rx, ry+rh)),
        ((rx, ry+rh), (rx, ry)),
    ]
    def ccw(a, b, c):
        return (c[1]-a[1])*(b[0]-a[0]) > (b[1]-a[1])*(c[0]-a[0])
    def intersect(a, b, c, d):
        return ccw(a, c, d) != ccw(b, c, d) and ccw(a, b, c) != ccw(a, b, d)
    for e1, e2 in edges:
        if intersect((x1, y1), (x2, y2), e1, e2):
            return True
    # Also check if both points are inside the rect (fully inside)
    if _point_in_rect(x1, y1, rect) or _point_in_rect(x2, y2, rect):
        return True
    return False
from typing import List, Tuple
import math


def _inflate_obstacles(obstacles: List[Tuple[float, float, float, float]], inflation: float):
    if inflation <= 0:
        return obstacles
    inflated = []
    for ox, oy, ow, oh in obstacles:
        inflated.append((ox - inflation, oy - inflation, ow + 2 * inflation, oh + 2 * inflation))
    return inflated


def _point_in_rect(x: float, y: float, rect: Tuple[float, float, float, float]) -> bool:
    rx, ry, rw, rh = rect
    # Use strict < and > to avoid edge ambiguity
    return (rx < x < rx + rw) and (ry < y < ry + rh)


def _compress_path(path: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
    # Remove intermediate colinear points (straight lines)
    if len(path) < 3:
        return path
    out = [path[0]]
    for i in range(1, len(path) - 1):
        x0, y0 = out[-1]
        x1, y1 = path[i]
        x2, y2 = path[i + 1]
        # Check colinearity via cross product
        if abs((x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)) < 1e-6:
            # skip the middle point
            continue
        out.append(path[i])
    out.append(path[-1])
    return out


def generate_coverage_path(width: float, height: float, obstacles: List[Tuple[float, float, float, float]], *, step: float = 10.0, inflation: float = 0.0, compress: bool = True) -> list:
    """
    Generate a boustrophedon-like coverage path for a rectangular wall, detouring around obstacles to cover all reachable free space.
    Returns a list of segments (each a list of points).
    """
    width = max(0.0, float(width))
    height = max(0.0, float(height))
    step = max(0.1, float(step))
    obs = _inflate_obstacles(obstacles or [], inflation)

    def get_free_segments(y: float) -> List[Tuple[float, float]]:
        segments = []
        blocked = []
        for ox, oy, ow, oh in obs:
            if oy < y < oy + oh:
                blocked.append((ox, ox + ow))
        blocked.sort()
        merged = []
        for b in blocked:
            if not merged or b[0] > merged[-1][1]:
                merged.append(list(b))
            else:
                merged[-1][1] = max(merged[-1][1], b[1])
        last = 0.0
        for b in merged:
            if b[0] > last:
                segments.append((last, min(b[0], width)))
            last = max(last, b[1])
        if last < width:
            segments.append((last, width))
        return [(max(0.0, s), min(width, e)) for s, e in segments if e - s > 1e-3]

    all_segments = []
    y = 0.0
    direction = 1
    rows = max(1, int(math.ceil(height / step)))
    prev_row_segments = None
    for row in range(rows + 1):
        segments = get_free_segments(y)
        row_segments = []
        segs = segments if direction == 1 else list(reversed(segments))
        for seg in segs:
            x0, x1 = seg if direction == 1 else (seg[1], seg[0])
            n_points = max(2, int(abs(x1 - x0) / step) + 1)
            xs = [x0 + (x1 - x0) * i / (n_points - 1) for i in range(n_points)]
            if direction == -1:
                xs = xs[::-1]
            segment = []
            for x in xs:
                pt = (round(x, 3), round(y, 3))
                if not any(_point_in_rect(x, y, r) for r in obs):
                    segment.append(pt)
            if segment:
                row_segments.append(segment)
        # Connect every segment in this row to the closest segment in the previous row
        if prev_row_segments is not None and row_segments:
            for seg in row_segments:
                # Find the closest end in prev_row_segments
                min_dist = float('inf')
                min_idx = 0
                for i, prev_seg in enumerate(prev_row_segments):
                    d = abs(prev_seg[-1][0] - seg[0][0])
                    if d < min_dist:
                        min_dist = d
                        min_idx = i
                start = prev_row_segments[min_idx][-1]
                end = seg[0]
                # Try direct connector
                blocked = False
                for r in obs:
                    if _line_intersects_rect(start, end, r):
                        blocked = True
                        break
                connector = []
                if not blocked:
                    connector = [start, end]
                else:
                    # Route around: go horizontally to just outside obstacle, then down, then to end
                    for r in obs:
                        if _line_intersects_rect(start, end, r):
                            left = r[0] - 1
                            right = r[0] + r[2] + 1
                            if abs(start[0] - left) < abs(start[0] - right):
                                mid_x = left
                            else:
                                mid_x = right
                            # Route: start -> (mid_x, start[1]) -> (mid_x, end[1]) -> end
                            candidate = [start, (mid_x, start[1]), (mid_x, end[1]), end]
                            # Check all segments of candidate
                            safe = True
                            for i in range(len(candidate)-1):
                                for r2 in obs:
                                    if _line_intersects_rect(candidate[i], candidate[i+1], r2):
                                        safe = False
                                        break
                                if not safe:
                                    break
                            if safe:
                                connector = candidate
                            break
                # Only add connector if all segments are outside obstacles
                if connector:
                    safe = True
                    for i in range(len(connector)-1):
                        for r in obs:
                            if _line_intersects_rect(connector[i], connector[i+1], r):
                                safe = False
                                break
                        if not safe:
                            break
                    if safe:
                        all_segments.append(connector)
        for seg in row_segments:
            all_segments.append(seg)
        prev_row_segments = row_segments
        y += step
        direction *= -1
        if y > height:
            break

    # Optionally compress each segment
    if compress:
        all_segments = [_compress_path(seg) for seg in all_segments if seg]

    # Remove empty segments
    all_segments = [seg for seg in all_segments if seg and len(seg) > 1]
    return all_segments
