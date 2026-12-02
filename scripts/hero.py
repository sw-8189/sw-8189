"""Render the profile masthead and its orthographically projected trefoil."""

from math import atan2, cos, degrees, pi, radians, sin, sqrt
from pathlib import Path
from struct import pack


def centerline(t):
    radial = 1.68 + 0.76 * cos(3 * t)
    return radial * cos(2 * t), radial * sin(2 * t), 0.96 * sin(3 * t)


def project(point, yaw):
    """Orient the knot in the camera frame, preserving its camera-space depth."""
    x, y, z = point
    pitch, roll = radians(29), radians(-24)
    x, z = x * cos(yaw) + z * sin(yaw), -x * sin(yaw) + z * cos(yaw)
    y, z = y * cos(pitch) - z * sin(pitch), y * sin(pitch) + z * cos(pitch)
    return x * cos(roll) - y * sin(roll), x * sin(roll) + y * cos(roll), z


def project_rib(t, yaw):
    x, y, depth = project(centerline(t), yaw)
    before = project(centerline(t - 0.001), yaw)
    after = project(centerline(t + 0.001), yaw)
    dx, dy, dz = (b - a for a, b in zip(before, after))
    # A plane normal to the tangent projects to an ellipse, edge-on at dz = 0.
    scale = 67
    radius = 0.40 * scale
    minor = max(0.9, radius * abs(dz) / sqrt(dx * dx + dy * dy + dz * dz))
    angle = degrees(atan2(dx, -dy))
    if cos(radians(angle)) + sin(radians(angle)) < 0:
        angle += 180
    angle = (angle + 180) % 360 - 180
    return 752 + scale * x, 178 + scale * y, depth, minor, angle, radius


def ribs():
    """Draw each copper lamella from back to front, including its bevel."""
    output = []
    for i in range(268):
        t = 2 * pi * i / 268
        x, y, depth, minor, angle, radius = project_rib(t, radians(-17))
        # Recessed strands sit in the occlusion shadow of the front turns.
        swatch = max(0, min(7, round((depth + 1.9) * 7 / 3.8)))
        # A narrower inner tube shows through the spaces between the ribs
        # when the camera sees a slice almost edge-on.
        output.append((depth - .32,
            f'<circle r="{radius*.66:.2f}" transform="translate({x:.2f} {y:.2f}) rotate({angle:.2f})" '
            f'fill="url(#c{max(0,swatch-2)})"/>'))
        output.append((depth,
            f'<ellipse cx="0" cy="0" rx="{radius:.2f}" ry="{minor:.2f}" '
            f'transform="translate({x:.2f} {y:.2f}) rotate({angle:.2f})" '
            f'fill="url(#c{swatch})" stroke="url(#rim{swatch})" stroke-width="0.85"/>'
        ))
    return '\n'.join(element for _, element in sorted(output))


def copper_gradients():
    # Dark outer edge, satin orange body and a narrow ivory reflection.
    face = ["#68311e", "#cb4830", "#fb7843", "#f9ad6a", "#ee7544", "#b34121", "#712412"]
    edge = ["#9a3a23", "#ffe1a2", "#ffad6e", "#af4624", "#492119"]
    stops = [0, 0.12, 0.29, 0.37, 0.50, 0.78, 1]
    gradients = []
    for i in range(8):
        light = 0.60 + 0.4 * i / 7
        for prefix, palette, offsets in (("c", face, stops), ("rim", edge, [0, .24, .44, .72, 1])):
            segments = []
            for color, offset in zip(palette, offsets):
                rgb = [round(int(color[j:j + 2], 16) * light) for j in (1, 3, 5)]
                tone = '#' + ''.join(f'{channel:02x}' for channel in rgb)
                segments.append(f'<stop offset="{offset}" stop-color="{tone}"/>')
            gradients.append(f'<linearGradient id="{prefix}{i}">' + ''.join(segments) + '</linearGradient>')
    return '\n'.join(gradients)


def render_sculpture():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="552 -18 400 400" role="img" aria-labelledby="title">
<title id="title">Copper trefoil sculpture</title>
<defs>{copper_gradients()}</defs>
{ribs()}
</svg>
'''


def unit(vector):
    length = sqrt(sum(value * value for value in vector))
    return tuple(value / length for value in vector)


def cross(a, b):
    ax, ay, az = a
    bx, by, bz = b
    return ay*bz - az*by, az*bx - ax*bz, ax*by - ay*bx


def subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def render_model():
    """Binary STL of the same trefoil, closed around both parametric axes."""
    rings = []
    slices, sides = 576, 28
    for i in range(slices):
        t = 2 * pi * i / slices
        center = centerline(t)
        tangent = unit(subtract(centerline(t + .001), centerline(t - .001)))
        normal = unit(cross((0, 0, 1), tangent))
        binormal = cross(tangent, normal)
        radius = .362 + .038 * cos(96 * t)
        vertices = []
        for j in range(sides):
            phi = 2 * pi * j / sides
            vertices.append(tuple(
                c + radius * (n * cos(phi) + b * sin(phi))
                for c, n, b in zip(center, normal, binormal)
            ))
        rings.append(vertices)
    model = bytearray(b'4vvvv | Copper trefoil'.ljust(80, b'\x00'))
    model.extend(pack('<I', 2 * slices * sides))
    for i, ring in enumerate(rings):
        after = rings[(i + 1) % slices]
        for j in range(sides):
            k = (j + 1) % sides
            for a, b, c in ((ring[j], ring[k], after[k]), (ring[j], after[k], after[j])):
                normal = unit(cross(subtract(b, a), subtract(c, a)))
                model.extend(pack('<12fH', *normal, *a, *b, *c, 0))
    return bytes(model)


def render_hero():
    """Return a self-contained SVG. The wordmark uses hand-cut vector glyphs."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="390" viewBox="0 0 1000 390" role="img" aria-labelledby="title desc">
<title id="title">4vvvv — AI agents &amp; security</title>
<desc id="desc">The GitHub profile of sw-8189. A folded copper trefoil floats beside the 4vvvv wordmark.</desc>
<defs>
{copper_gradients()}
<radialGradient id="shadow"><stop stop-color="#594a3c" stop-opacity=".23"/><stop offset=".48" stop-color="#867566" stop-opacity=".11"/><stop offset="1" stop-color="#a4998a" stop-opacity="0"/></radialGradient>
<path id="v" d="M0 27H22L38 72 54 27H76L48 102H28Z"/>
</defs>
<style>
  .knot {{transform-origin:752px 178px;animation:orbit 10s ease-in-out infinite}}
  .shadow {{transform-origin:755px 355px;animation:shade 10s ease-in-out infinite}}
  @keyframes orbit {{0%,100%{{transform:perspective(850px) rotateY(-4deg) rotateZ(-1.6deg) translateY(2px)}}50%{{transform:perspective(850px) rotateY(6deg) rotateZ(1.8deg) translateY(-6px)}}}}
  @keyframes shade {{0%,100%{{transform:scaleX(1);opacity:1}}50%{{transform:scaleX(.92);opacity:.78}}}}
  @media (max-width:480px) {{.handle,.discipline{{font-size:27px;letter-spacing:.2px}}}}
  @media (prefers-reduced-motion:reduce) {{.knot,.shadow{{animation:none}}}}
</style>
<rect width="1000" height="390" rx="3" fill="#f4f1e9"/>
<g fill="none" stroke="#dcd9cf">
  <path d="M42 68H467 M42 321H467"/>
  <circle cx="752" cy="186" r="151" stroke-dasharray="1 6"/>
  <path d="M535 186h14m-7-7v14m411-7h14m-7-7v14" stroke="#aaa69b"/>
</g>
<g transform="translate(43 31)" fill="#ed4b28">
  <path d="M0 18 9 0h6L6 18zm11 0 9-18h6l-9 18zm11 0L31 0h6l-9 18z"/>
</g>
<g fill="#171917" font-family="Consolas,Menlo,monospace">
  <text class="handle" x="94" y="47" font-size="20" letter-spacing=".7">@sw-8189</text>
  <text class="discipline" x="44" y="350" font-size="19" letter-spacing="1.2">NETWORK ENGINEERING</text>
</g>
<g fill="#171917" transform="translate(38 106) scale(1.16)">
  <path fill-rule="evenodd" d="M54 0h26v61h14v19H80v22H57V80H0V62ZM57 24 26 61h31Z"/>
  <use href="#v" x="86"/><use href="#v" x="154"/><use href="#v" x="222"/><use href="#v" x="290"/>
</g>
<text x="44" y="277" fill="#171917" font-family="'Helvetica Neue',Helvetica,Arial,sans-serif" font-weight="500" font-size="36" letter-spacing="-1">AI agents &amp; security</text>
<ellipse class="shadow" cx="755" cy="355" rx="155" ry="20" fill="url(#shadow)"/>
<g class="knot">
{ribs()}
</g></svg>
'''


if __name__ == '__main__':
    assets = Path(__file__).resolve().parents[1] / 'assets'
    (assets / 'hero.svg').write_text(render_hero(), encoding='utf-8')
    (assets / 'sculpture.svg').write_text(render_sculpture(), encoding='utf-8')
    (assets / 'trefoil.stl').write_bytes(render_model())
