"""Self-contained, animated illustrations for the project gallery."""
from math import cos, exp, pi, sin, sqrt, tau
from random import Random
from pathlib import Path


def line(points, color, width=1, opacity=1, extra=""):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return (f'<path d="M{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'opacity="{opacity:.2f}" stroke-linecap="round" {extra}/>')


def spark(x, y, r, color="#e1faff", animate=False):
    pulse = ' class="pulse"' if animate else ''
    return (f'<g transform="translate({x:.1f} {y:.1f})"><g{pulse}>'
            f'<circle r="{r*3:.1f}" fill="url(#bloom)"/>'
            f'<circle r="{r:.1f}" fill="{color}"/></g></g>')


def plate(title, colors, body):
    a, b, night, glow = colors
    rng = Random(title)
    stars = []
    for _ in range(135):
        x, y, r = rng.randrange(560), rng.randrange(310), rng.uniform(.24,1.1)
        stars.append(f'<circle cx="{x}" cy="{y}" r="{r:.1f}" opacity="{rng.uniform(.12,.8):.2f}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 310" width="560" height="310" role="img">
<title>{title}</title>
<defs>
  <radialGradient id="sky" r=".73"><stop stop-color="{glow}"/><stop offset="1" stop-color="{night}"/></radialGradient>
  <radialGradient id="bloom"><stop stop-color="{a}" stop-opacity=".9"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
  <linearGradient id="silk" x2="1" y2=".36"><stop stop-color="{a}"/><stop offset=".48" stop-color="#f4ffff"/><stop offset="1" stop-color="{b}"/></linearGradient>
  <linearGradient id="glass" x2=".93" y2=".65"><stop stop-color="{a}" stop-opacity=".64"/><stop offset=".27" stop-color="{a}" stop-opacity=".1"/><stop offset=".65" stop-color="{b}" stop-opacity=".24"/><stop offset="1" stop-color="{a}" stop-opacity=".55"/></linearGradient>
  <filter id="soft" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="5"/></filter>
</defs>
<style>
@media (prefers-reduced-motion:no-preference) {{
  .float {{animation: float 5s ease-in-out infinite alternate}}
  .pulse {{animation: pulse 2.7s ease-in-out infinite alternate}}
  .stream {{animation: stream 7s linear infinite}}
  @keyframes float {{to {{transform:translateY(-7px)}}}}
  @keyframes pulse {{to {{opacity:.32}}}}
  @keyframes stream {{to {{stroke-dashoffset:-200}}}}
}}
</style>
<rect width="560" height="310" fill="url(#sky)"/>
<g fill="{a}">{''.join(stars)}</g>
{''.join(body)}
</svg>
'''


def retrieval():
    pieces = ['<ellipse cx="280" cy="248" rx="181" ry="34" opacity=".21" fill="url(#bloom)"/>']
    plate_path = 'M-132 -7 -14 -54 Q0 -59 14 -54 L132 -7 Q148 0 132 7 L14 54 Q0 59 -14 54 L-132 7 Q-148 0 -132 -7Z'
    for layer in range(4):
        y = 211 - 36*layer
        pieces.append(f'<g transform="translate(280 {y})">')
        if layer == 3:
            pieces.append('<g class="float">')
        pieces.extend([
            f'<path d="{plate_path}" stroke="#3dc8ff" fill="none" filter="url(#soft)" stroke-width="5" opacity=".53"/>',
            f'<path d="{plate_path}" transform="translate(0 5)" fill="#073677" fill-opacity=".46" stroke="#619fff"/>',
            f'<path d="{plate_path}" fill="url(#glass)" stroke="url(#silk)" stroke-width="1.8"/>',
            f'<path d="{plate_path}" transform="scale(.9)" fill="none" stroke="#afffff" stroke-opacity=".4"/>',
            '<path d="M-101 19 0 59 101 19" fill="none" stroke="#b4ffff" stroke-width="2" stroke-opacity=".7"/>',
            '<ellipse rx="56" ry="22" fill="url(#bloom)" opacity=".77"/>',
        ])
        if layer == 3:
            for i in range(1,8):
                pieces.append(f'<ellipse rx="{i*10}" ry="{i*4}" stroke="#bbffff" stroke-width=".95" fill="none" opacity=".78"/>')
            pieces.append(spark(0,0,5))
            pieces.append('</g>')
        pieces.append('</g>')
    for x,y in [(280,58),(218,121),(342,95)]:
        pieces.append(line([(x,y-31),(x,y+88)],"#94ffff",1,.52))
        pieces.append(spark(x,y-31,2.7,animate=True))
    for i in range(2):
        pieces.append(f'<ellipse cx="280" cy="160" rx="{209+i*13}" ry="{80+i*6}" transform="rotate(-12 280 160)" stroke="#65d6ff" stroke-opacity=".22" fill="none" stroke-dasharray="2 5"/>')
    return plate('Retrieval through layers of glass', ("#85ffff","#2675ed","#061329","#103676"), pieces)


def learning():
    art = ['<ellipse cx="280" cy="233" rx="196" ry="30" fill="url(#bloom)" opacity=".42"/>']
    for direction in (-1,1):
        art.append(f'<g transform="translate(280 229) scale({direction} 1)">')
        art.append('<path d="M0 7 Q95 -18 173 -9 L151 -119 Q63 -145 0 -59Z" fill="#171545" stroke="#9b89fe" stroke-width="2"/>')
        for j in range(26):
            t = j/25
            x, y = 170 - 57*t, -21 - 76*t
            path = f'M0 0 C28 {-30-49*t:.1f} 101 {-14-54*t:.1f} {x:.1f} {y:.1f} L{x-20:.1f} {y-94:.1f} Q45 {-132-43*t:.1f} 0 -91Z'
            if j in (0, 25):
                art.append(f'<path d="{path}" fill="url(#glass)" fill-opacity=".48" stroke="url(#silk)" stroke-width="1.3"/>')
            else:
                art.append(f'<path d="{path}" fill="none" stroke="url(#silk)" stroke-width=".85" opacity=".54"/>')
        art.append('</g>')
    art.append('<ellipse cx="280" cy="131" rx="75" ry="130" fill="url(#bloom)" opacity=".52"/>')
    for i in range(13):
        x, y = 280 + sin(i*2.4)*(21+i*4), 42+i*6.4
        art.append(line([(280+(x-280)*.37,187),(x,y)],"#d4b1ff",.8,.38))
        art.append(spark(x,y,1+i%3*.6,animate=i%2==0))
    art.append('<path class="float" d="M280 34 Q283 55 297 59 Q283 61 280 84 Q277 61 263 59 Q277 55 280 34" fill="#fff9fe"/>')
    return plate("An open book of luminous pages", ("#9ab0ff","#fa99f9","#100e2e","#422774"), art)


def hypergraph():
    rng = Random(9)
    nodes = []
    for i in range(83):
        y = 1 - 2*(i+.5)/83
        phi = i * pi*(3-sqrt(5))
        radius = sqrt(1-y*y)
        nodes.append((cos(phi)*radius,y,sin(phi)*radius))
    nodes.sort(key=lambda p:p[2])

    def project(v):
        x,y,z = v
        return 280+x*123+z*11, 155+y*120

    art = ['<circle cx="280" cy="155" r="121" fill="#042b3e" fill-opacity=".52" stroke="#96fff0" stroke-opacity=".42"/>']
    for index, v in enumerate(nodes):
        x,y = project(v)
        if index == 40:
            art.append('<circle cx="280" cy="155" r="118" fill="url(#bloom)" opacity=".39"/>')
        for w in nodes[index+1:]:
            dist = sum((a-b)**2 for a,b in zip(v,w))
            if dist < .27:
                art.append(line([(x,y),project(w)],"url(#silk)",.94,.49+.32*v[2]))
        if index%4==0:
            art.append(line([(x,y),(280,155)],"#5adcec",.7,.44))
        art.append(spark(x,y,1.8+v[2]+rng.random(),animate=index%6==0))
    for i in range(3):
        tilt = -18+9*i
        art.append(f'<ellipse cx="280" cy="155" rx="{189+i*6}" ry="{40+i*5}" transform="rotate({tilt} 280 155)" fill="none" stroke="url(#silk)" stroke-width="1" opacity=".56"/>')
    art.append(spark(280,155,8))
    art.append(spark(99,214,4,animate=True))
    art.append(spark(483,151,3))
    return plate("A constellation of connected hypergraph nodes", ("#63ffe7","#69bffe","#04182a","#075867"), art)


def flight():
    art = ['<circle cx="331" cy="126" r="115" fill="url(#bloom)" opacity=".5"/>',
           '<linearGradient id="dawn" x2="0" y2="1"><stop stop-color="#fff9dd"/><stop offset=".64" stop-color="#faabd8"/><stop offset="1" stop-color="#ae8af4"/></linearGradient>',
           '<circle cx="331" cy="126" r="62" fill="url(#dawn)"/>']
    for i in range(36):
        t = i/35
        points = []
        for x in range(-4,570,6):
            hills = (73*exp(-((x-125-47*t)/82)**2) + 62*exp(-((x-482+71*t)/92)**2))
            y = 194 + 151*t - hills*(1.08-.51*t) + 11*sin(x*.023+t*6) + 3*sin(.083*x+t*4)
            points.append((x,y))
        coords = " ".join(f"{x},{y:.1f}" for x,y in points)
        art.append(f'<path d="M{coords} L565 350H-5Z" stroke="none" fill="#101638"/>')
        art.append(line(points,"url(#silk)",1.1,.27+.6*(1-t)))
    path = "M49 206 Q160 83 288 163 T523 74"
    art.append(f'<path d="{path}" stroke="#ffbaec" stroke-width="5" fill="none" filter="url(#soft)"/>')
    art.append(f'<path d="{path}" stroke="#ffddfb" stroke-width="1.7" fill="none"/>')
    art.append(f'<path class="stream" d="{path}" stroke="#fff" stroke-dasharray="4 96" stroke-width="4" stroke-linecap="round" fill="none"/>')
    art += [spark(49,206,4),spark(523,74,4,animate=True)]
    return plate("Flight path above terrain at dusk", ("#e99cff","#718fff","#0e1030","#573e8e"), art)


def render_projects():
    return {
        "project-rag.svg": retrieval(),
        "project-learning.svg": learning(),
        "project-hegcl.svg": hypergraph(),
        "project-dataset.svg": flight(),
    }


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / "assets"
    for filename, content in render_projects().items():
        (folder / filename).write_text(content, encoding="utf-8")
