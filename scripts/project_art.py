"""Render four self-contained project plates for the profile README."""

from itertools import combinations
from math import cos, exp, pi, sin, sqrt
from pathlib import Path


INK = "#171917"
PAPER = "#f4f1e9"
ORANGE = "#ed4b28"


def outline(points, closed=True):
    coords = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return "M" + coords + ("Z" if closed else "")


def surface(points, color, edge="none", width=1):
    return (f'<path d="{outline(points)}" fill="{color}" stroke="{edge}" '
            f'stroke-width="{width}" stroke-linejoin="round"/>')


def line(points, color, width=1, opacity=1):
    return (f'<path d="{outline(points, False)}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" opacity="{opacity}" stroke-linecap="round"/>')


def iso(x, y, z, cx, cy):
    return cx + .9 * x - .75 * y, cy + .27 * x + .37 * y - z


def plate(title, description, artwork, dark=False):
    paper, ink = (INK, PAPER) if dark else (PAPER, INK)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="560" height="310" viewBox="0 0 560 310" role="img" aria-labelledby="title desc">
<title id="title">{title}</title><desc id="desc">{description}</desc>
<defs>
  <radialGradient id="shadow"><stop stop-color="#201b16" stop-opacity=".28"/><stop offset="1" stop-color="#201b16" stop-opacity="0"/></radialGradient>
  <linearGradient id="copper" x2="1" y2=".7" gradientUnits="objectBoundingBox"><stop stop-color="#ffb089"/><stop offset=".48" stop-color="#f96e42"/><stop offset="1" stop-color="#da3a20"/></linearGradient>
  <linearGradient id="ceramic" x2=".85" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#fffdf5"/><stop offset="1" stop-color="#b9b7ab"/></linearGradient>
</defs>
<style>
@media (prefers-reduced-motion:no-preference) {{
  .lift {{animation:lift 7s ease-in-out infinite alternate}}
  .trace {{animation:trace 8s linear infinite}}
  @keyframes lift {{from {{transform:translateY(0)}} to {{transform:translateY(-6px)}}}}
  @keyframes trace {{to {{stroke-dashoffset:-42}}}}
}}
</style>
<rect width="560" height="310" fill="{paper}"/>
{artwork}
<text x="24" y="284" fill="{ink}" font-family="Helvetica Neue,Arial,sans-serif" font-size="37" font-weight="600" letter-spacing="-1.9">{title}</text>
<path d="M516 279l17-17m-14 0h14v14" fill="none" stroke="{ink}" stroke-width="2.2" stroke-linecap="square"/>
</svg>
'''


def rounded_plate():
    # Sample rounded corners so a single affine projection works for every layer.
    pts = []
    for cx, cy, start in [(115, 63, 0), (-115, 63, 90), (-115, -63, 180), (115, -63, 270)]:
        for step in range(7):
            a = (start + step * 15) * pi / 180
            pts.append((cx + 12 * cos(a), cy + 12 * sin(a)))
    return pts


def retrieval():
    pieces = ['<ellipse cx="286" cy="225" rx="172" ry="31" fill="url(#shadow)"/>']
    rim = rounded_plate()
    for layer in range(7):
        selected = layer == 4
        offset = 44 if selected else layer * 2
        z = layer * 14

        def project(x, y, depth=0):
            return iso(x + offset, y, z + depth, 273, 178)

        if layer == 6:
            pieces.append('<g class="lift">')
        pieces.append(surface([project(x, y, -3.2) for x, y in rim],
                              "#9f351e" if selected else "#72746c"))
        pieces.append(surface([project(x, y) for x, y in rim],
                              "url(#copper)" if selected else "url(#ceramic)",
                              "#d24929" if selected else "#8a8c83", .9))
        if layer == 6:
            for i in range(13):
                # A fingerprint of nested retrieval contours is engraved into the lid.
                radius = 1 - i / 15
                ring = []
                for k in range(81):
                    a = k * pi / 40
                    wave = 1 + .07 * sin(3 * a) + .08 * sin(2 * a - 1)
                    ring.append(project(7 + 88 * radius * wave * cos(a),
                                        43 * radius * wave * sin(a), .5))
                pieces.append(line(ring, "#696d64", 1.35))
            x, y = project(7, 0)
            pieces.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="4" ry="2" fill="{ORANGE}"/>')
            pieces.append("</g>")
    return plate("Retrieval", "An exploded stack of ceramic retrieval layers with one copper sheet selected.", "".join(pieces))


def arch(cx, cy, z, orange):
    """Project an extruded arcade block. The inner soffit reveals its depth."""
    outer, inner, leg, depth = 48, 27, 32, 43

    def project(x, y, h):
        return iso(x, y, z + h, cx, cy)

    soffit = [(inner * cos(pi * i / 40), leg + inner * sin(pi * i / 40))
              for i in range(41)]
    # Concave front face, with the portal cut out of its bottom edge.
    profile = [(-outer, 0), (-outer, 80), (outer, 80), (outer, 0), (inner, 0),
               *soffit, (-inner, 0)]
    edge = "#b9b9ad" if not orange else "#db4e2a"
    elements = [surface([project(x, -depth, h) for x, h in profile],
                        "#454a43" if not orange else "#862e1c")]
    for i in range(20, 40):
        x1, z1 = soffit[i]
        x2, z2 = soffit[i + 1]
        light = int(84 + 63 * (i - 20) / 20)
        tone = f"rgb({light},{light + 1},{light - 6})"
        if orange:
            tone = f"rgb({light + 39},{int(light * .47)},{int(light * .30)})"
        elements.append(surface([project(x1, 0, z1), project(x1, -depth, z1),
                                 project(x2, -depth, z2), project(x2, 0, z2)],
                                tone, tone, .6))
    elements.append(surface([project(-outer, 0, 80), project(-outer, -depth, 80),
                             project(outer, -depth, 80), project(outer, 0, 80)],
                            "#ff9d72" if orange else "#fffdf3", edge, .7))
    for x, bottom, top in [(outer, 0, 80), (-inner, 0, leg)]:
        elements.append(surface([project(x, 0, bottom), project(x, -depth, bottom),
                                 project(x, -depth, top), project(x, 0, top)],
                                "#a23b22" if orange else "#95998d", edge, .6))
    elements.append(surface([project(x, 0, h) for x, h in profile],
                            "url(#copper)" if orange else "url(#ceramic)", edge, .7))
    return "".join(elements)


def learning():
    parts = []
    for x in range(-5, 6):
        parts.append(line([iso(x * 42, j, 0, 281, 202) for j in (-125, 125)], "#d2d9c9", .65, .13))
    for y in range(-3, 4):
        parts.append(line([iso(j, y * 42, 0, 281, 202) for j in (-220, 220)], "#d2d9c9", .65, .13))
    for x, y, z, terra in [(0, -49, 0, False), (98, -49, 0, False),
                          (-98, 0, 0, False), (0, 0, 0, False), (98, 0, 0, False),
                          (-49, 0, 80, False), (49, 0, 80, True)]:
        cx, cy = iso(x, y, 0, 271, 204)
        block = arch(cx, cy, z, terra)
        parts.append(f'<g class="lift">{block}</g>' if terra else block)
    model = '<g transform="translate(19,23) scale(.93)">' + "".join(parts) + "</g>"
    return plate("Learning", "Two storeys of interlocking architectural arches, with a terracotta module lifting from the upper row.", model, True)


def hypergraph():
    # Derive the convex hull of a Fibonacci sphere, retaining front and rear
    # triangles separately to layer its nodes around the inner hyperedges.
    count = 28
    cloud = []
    for i in range(count):
        h = 1 - 2 * (i + .5) / count
        angle = pi * (3 - sqrt(5)) * i + .5
        radius = sqrt(1 - h * h)
        cloud.append((radius * cos(angle), h, radius * sin(angle)))

    faces = []
    for ids in combinations(range(count), 3):
        a, b, c = (cloud[i] for i in ids)
        u, v = [[p - q for p, q in zip(pt, a)] for pt in (b, c)]
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        offsets = [sum(k*(p-q) for k, p, q in zip(n, pt, a)) for pt in cloud]
        if min(offsets) >= -1.e-8 or max(offsets) <= 1.e-8:
            faces.append((sum(cloud[j][2] for j in ids)/3, ids))

    def project(point, scale=1):
        x, y, z = point
        return (285 + (x*128 - y*32 + z*12)*scale,
                137 + (x*28 + y*96 - z*7)*scale)

    rear, front = [], []
    for depth, ids in sorted(faces):
        side = front if depth > 0 else rear
        brightness = int(49 + 81 * (depth + 1) / 2)
        points = [project(cloud[j]) for j in ids]
        color = f"rgb({brightness},{brightness+3},{brightness})"
        side.append(surface(points, "#1e211f" if depth < 0 else "none", color, .9))
    for i, point in enumerate(cloud):
        x, y = project(point)
        z = point[2]
        side = front if z > 0 else rear
        side.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3+z:.1f}" fill="{PAPER if z>0 else "#858b85"}"/>')

    # Connected copper facets fold through the core and back into the outer
    # network. Fine engraved seams make their different planes legible.
    core = []
    for ids, fill in [((19, 24, 16), "#ff9366"), ((19, 11, 16), "#b94023"),
                      ((16, 11, 8), "#eb5b31"), ((11, 3, 8), "#ae3921"),
                      ((11, 6, 3), "#fa794a"), ((6, 1, 3), "#cd4827")]:
        points = [project(cloud[j], .79) for j in ids]
        core.append(surface(points, fill, "#ffab7e", 1.4))
        for fraction in (.24, .48, .72):
            seams = [(x + (points[2][0] - x)*fraction, y + (points[2][1] - y)*fraction)
                     for x, y in points[:2]]
            core.append(line(seams, "#ffbe9b", .65, .7))
        for j, pt in zip(ids, points):
            core.append(line([pt, project(cloud[j])], "#f59670", 1.3))
    art = "".join(rear) + '<g class="lift">' + "".join(core) + "</g>" + "".join(front)
    return plate("Hypergraphs", "Connected copper triangular hyperedges within an open spatial network.", art, True)


def flight():
    def terrain(x, y):
        peaks = [(30, 2, 90, 60, 38), (-53, -16, 54, 36, 31), (84, -47, 38, 36, 30)]
        return sum(h * exp(-((x-cx)/w)**2 - ((y-cy)/d)**2) for cx, cy, h, w, d in peaks)

    def project(x, y, height=None):
        return iso(x, y, terrain(x, y) if height is None else height, 295, 164)

    def route(t):
        x = -151 + 273 * t
        y = 45 * sin(t * 1.55 * pi + .35)
        return project(x, y, terrain(x, y) + 25 + 9 * sin(t*pi))

    art = ['<ellipse cx="300" cy="221" rx="186" ry="28" fill="url(#shadow)"/>']
    for y in range(-88, 89, 4):
        ridge = [project(x,y) for x in range(-145, 146, 3)]
        edge = [project(145,y,-5), project(-145,y,-5)]
        art.append(surface(ridge + edge, "#ebe9de"))
        art.append(line(ridge, "#5d6258", 1.0))
    for t in (0, 1):
        x = -151 + 273 * t
        y = 45 * sin(t * 1.55 * pi + .35)
        art.append(line([project(x, y), route(t)], "#ce673e", 1, .7))
    # A continuous flight line sits above the engraved surface; its moving
    # highlight is confined to the route and respects reduced-motion settings.
    pts = [route(i/120) for i in range(121)]
    art.append(line(pts, ORANGE, 3.6))
    art.append(f'<path class="trace" d="{outline(pts,False)}" fill="none" stroke="#ffba8f" stroke-width="1.8" stroke-dasharray="5 37"/>')
    for t in (0, 1):
        x,y = route(t)
        art.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.8" fill="{PAPER}" stroke="{ORANGE}" stroke-width="2.3"/>')
    return plate("Flight paths", "A vermilion flight path rises above a densely engraved topographic relief.", "".join(art))


def render_projects():
    return {"project-rag.svg": retrieval(), "project-learning.svg": learning(),
            "project-hegcl.svg": hypergraph(), "project-dataset.svg": flight()}


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / "assets"
    for name, content in render_projects().items():
        (folder / name).write_text(content, encoding="utf-8")
