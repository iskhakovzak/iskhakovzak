"""Isometric drawing: blocks, keycaps and slabs, with letters laid on them.

The ground has two axes: x runs to the right and down, y to the left and down. z goes up.
"""
from math import cos, pi, sin

from draw import ADV

C, S = 3 ** .5 / 2, .5
# matrices that lay a flat picture on a surface; add the position to them
TOP = (C, S, -C, S)  # on the ground, along x
LEFT = (C, S, 0, 1)  # on the front left side
RIGHT = (C, -S, 0, 1)  # on the front right side


def shade(color, k):
    """The colour with less light, or with more when k is above 1."""
    parts = (int(color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    return "#" + "".join(f"{round(v * k if k <= 1 else 255 - (255 - v) * (2 - k)):02x}" for v in parts)


def on(color):
    """The colour of letters that can be read on this colour."""
    r, g, b = (int(color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    return "#ffffff" if .299 * r + .587 * g + .114 * b < 165 else "#1f2328"


def write(sheet, string, size, weight, fill, matrix, middle=False):
    """A line of text laid on a surface."""
    uses, x = [], -len(string) * ADV * 50 if middle else 0
    sheet.text(string, 0, 0, size, "ink", weight)  # registers the letters
    sheet.items.pop()
    for i, ch in enumerate(string):
        if ch != " ":
            uses.append(f'<use href="#{weight}{ord(ch)}" x="{x + i * ADV * 100:.1f}"/>')
    k = size / 100
    a, b, c, d, e, f = matrix
    return (f'<g fill="{fill}" transform="matrix({a * k:.4f} {b * k:.4f} {c * k:.4f} {d * k:.4f} {e:.1f} {f:.1f})">'
            f'{"".join(uses)}</g>')


def path(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "Z"


class Space:
    """A place for solid things whose point (0, 0, 0) lies at (ox, oy) of the picture."""

    def __init__(self, ox, oy):
        self.ox, self.oy = ox, oy

    def at(self, x, y, z=0.0):
        return self.ox + (x - y) * C, self.oy + (x + y) * S - z

    def face(self, points, fill, extra=""):
        return f'<path d="{path([self.at(*p) for p in points])}" fill="{fill}"{extra}/>'

    def block(self, x, y, z, w, d, h, colors, extra=""):
        """A box; colors: top, front left side, front right side."""
        t = z + h
        # the right side is drawn under the left one as well, or the background would show in the seam
        return (self.face([(x, y + d, t), (x + w, y, t), (x + w, y, z), (x + w, y + d, z), (x, y + d, z)], colors[2], extra)
                + self.face([(x, y + d, t), (x + w, y + d, t), (x + w, y + d, z), (x, y + d, z)], colors[1], extra)
                + self.face([(x, y, t), (x + w, y, t), (x + w, y + d, t), (x, y + d, t)], colors[0], extra))

    def outline(self, x, y, w, d, z, r):
        """The edge of a surface with round corners, as a path."""
        r = min(r, w / 2, d / 2)
        out = ""
        for (cx, cy), (ax, ay), (bx, by) in (((x, y), (0, 1), (1, 0)), ((x + w, y), (-1, 0), (0, 1)),
                                             ((x + w, y + d), (0, -1), (-1, 0)), ((x, y + d), (1, 0), (0, -1))):
            p, q, s = self.at(cx + ax * r, cy + ay * r, z), self.at(cx, cy, z), self.at(cx + bx * r, cy + by * r, z)
            out += f'{"L" if out else "M"}{p[0]:.1f} {p[1]:.1f}Q{q[0]:.1f} {q[1]:.1f} {s[0]:.1f} {s[1]:.1f}'
        return out + "Z"

    def cap(self, x, y, w, d, h, colors, z=0.0, inset=3.0, r=4.0):
        """A keycap: the sides lean inwards and the surface has round corners.

        colors: surface, front left side, front right side. Returns the drawn sides and the outline of the surface.
        """
        i, t, m = inset, z + h, min(r, w / 2 - inset, d / 2 - inset) / 2
        # the sides reach a little under the surface, or the background would show at its round corners
        end, inner = [(x + i + m, y + d - i - m, t), (x + i, y + d - i, t), (x, y + d, z)], (x + w - i - m, y + d - i - m, t)
        both = [(x + w, y + d, z), (x + w, y, z), (x + w - i, y + i, t), (x + w - i - m, y + i + m, t), *end]
        left = [(x + w, y + d, z), (x + w - i, y + d - i, t), inner, *end]
        top = self.outline(x + i, y + i, w - 2 * i, d - 2 * i, t, r)
        return self.face(both, colors[2]) + self.face(left, colors[1]), top

    def slab(self, x, y, w, d, h, r, colors, z=0.0, edge=""):
        """A plate with round corners whose surface lies at z; colors: surface, front left side, front right side."""
        rim = []
        for (cx, cy), start in (((x + w - r, y + r), -pi / 2), ((x + w - r, y + d - r), 0), ((x + r, y + d - r), pi / 2)):
            rim += [(cx + r * cos(start + k * pi / 16), cy + r * sin(start + k * pi / 16)) for k in range(9)]
        seen = [self.at(px, py, z) for px, py in rim]
        # only the part of the rim between its rightmost and its leftmost point has a visible side
        a, b = (seen.index(pick(seen, key=lambda p: p[0])) for pick in (max, min))
        seen = seen[a:b + 1]
        name = f"side{round(x)}_{round(y)}_{round(z)}"
        ends = [self.at(px, py, z)[0] for px, py in ((x + r, y + d), (x + w, y + r))]
        turn = (self.at(x + w - r / 2, y + d - r / 2)[0] - ends[0]) / (ends[1] - ends[0])
        half = r * C / (ends[1] - ends[0])
        return (f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="{ends[0]:.1f}" x2="{ends[1]:.1f}">'
                f'<stop offset="{turn - half:.3f}" stop-color="{colors[1]}"/><stop offset="{turn + half:.3f}" stop-color="{colors[2]}"/>'
                f'</linearGradient><path fill="url(#{name})" d="{path(seen + [(px, py + h) for px, py in reversed(seen)])}"/>'
                f'<path fill="{colors[0]}"{edge} d="{self.outline(x, y, w, d, z, r)}"/>')
