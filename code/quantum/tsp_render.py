"""Pure-Python pygame renderer for TSP city graphs.

The desktop QUBO backend draws the problem/solution graphs with matplotlib and
saves PNGs. matplotlib has no Pyodide wheel and writes to a filesystem the
browser build lacks, so the web ("pysim") backend draws the same graphs directly
onto a pygame surface here. Standard library + pygame only (no numpy/matplotlib/
networkx), keeping the pygbag build clean.
"""

import pygame


def _layout(cities, rect, margin=28):
    """Map city (x, y) coords into ``rect`` (a pygame.Rect), preserving aspect-
    free fit with a margin. Returns ``[(px, py), ...]`` in screen space."""
    xs = [c[1][0] for c in cities]
    ys = [c[1][1] for c in cities]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span_x = (max_x - min_x) or 1.0
    span_y = (max_y - min_y) or 1.0

    inner_w = max(1, rect.width - 2 * margin)
    inner_h = max(1, rect.height - 2 * margin)
    points = []
    for _, (x, y) in cities:
        px = rect.left + margin + (x - min_x) / span_x * inner_w
        py = rect.top + margin + (y - min_y) / span_y * inner_h
        points.append((int(px), int(py)))
    return points


def draw_tsp_graph(
    surface,
    cities,
    order,
    rect,
    node_color=(0, 200, 255),
    edge_color=(0, 255, 120),
    bg_color=(20, 20, 30),
    label_color=(220, 220, 220),
    font=None,
    title=None,
    title_color=(255, 255, 255),
):
    """Draw a TSP graph into ``rect`` on ``surface``.

    ``cities`` = ``[(label, (x, y)), ...]``. ``order`` = list of city indices in
    visiting order (draws the tour edges as a closed cycle); pass ``None`` to draw
    nodes only (the unsolved "problem" view).
    """
    rect = pygame.Rect(rect)
    pygame.draw.rect(surface, bg_color, rect)
    if not cities:
        return

    points = _layout(cities, rect)
    n = len(points)

    # Tour edges (closed cycle) first, so nodes sit on top.
    if order:
        for i in range(n):
            a = points[order[i] % n]
            b = points[order[(i + 1) % n] % n]
            pygame.draw.line(surface, edge_color, a, b, 3)

    for idx, (px, py) in enumerate(points):
        pygame.draw.circle(surface, node_color, (px, py), 7)
        pygame.draw.circle(surface, (0, 0, 0), (px, py), 7, 1)
        if font is not None:
            label = font.render(str(idx), True, label_color)
            surface.blit(label, (px + 9, py - 8))

    if title and font is not None:
        surface.blit(font.render(title, True, title_color), (rect.left + 6, rect.top + 4))
