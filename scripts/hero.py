"""Build a standalone GitHub banner from the same textures as the interactive page."""
from base64 import b64encode
from io import BytesIO
from pathlib import Path

from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def embedded_texture(filename, width, quality):
    with Image.open(ASSETS / filename) as source:
        source.thumbnail((width, width), Image.Resampling.LANCZOS)
        encoded = BytesIO()
        source.save(encoded, "WEBP", quality=quality, method=6)
        return "data:image/webp;base64," + b64encode(encoded.getvalue()).decode("ascii")


def render_hero():
    sky = embedded_texture("space.jpg", 1730, 88)
    planet = embedded_texture("orbit.webp", 1150, 91)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="460" viewBox="0 0 1200 460" role="img" aria-labelledby="title desc">
<title id="title">4vvvv — AI agents &amp; security</title>
<desc id="desc">A luminous ice giant, a small moon and rings of dust in a field of stars.</desc>
<defs>
  <linearGradient id="ice" x1="0" x2=".88" y1=".2" y2=".8"><stop stop-color="#f4ffff"/><stop offset=".48" stop-color="#a0fbf5"/><stop offset="1" stop-color="#7eb6ff"/></linearGradient>
  <linearGradient id="shade"><stop stop-color="#030914" stop-opacity=".55"/><stop offset=".55" stop-color="#050b1c" stop-opacity="0"/></linearGradient>
  <path id="v" d="M0 2H22L44 64 66 2H88L56 87H32Z"/>
  <path id="spark" d="M-11 0Q-1 0 0-14 Q1 0 11 0Q1 0 0 14 Q-1 0-11 0" fill="#d6faff"/>
  <clipPath id="edge"><rect width="1200" height="460" rx="20"/></clipPath>
</defs>
<style>
  @media (prefers-reduced-motion:no-preference) {{
    .planet {{transform-origin:850px 228px; animation:drift 9s ease-in-out infinite alternate}}
    .north {{animation:glint 3s ease-in-out infinite alternate}}
    .east {{animation:glint 4.5s ease-in-out -3s infinite alternate}}
    @keyframes drift {{from {{transform:translateY(4px) rotate(-1deg)}} to {{transform:translateY(-5px) rotate(1.6deg)}}}}
    @keyframes glint {{from {{opacity:.16}} to {{opacity:1}}}}
  }}
</style>
<g clip-path="url(#edge)">
  <rect width="1200" height="460" fill="#050a17"/>
  <image xlink:href="{sky}" width="1200" height="460" preserveAspectRatio="xMidYMid slice"/>
  <rect width="1200" height="460" fill="url(#shade)"/>
  <g class="north"><use xlink:href="#spark" x="517" y="84"/><use xlink:href="#spark" x="1091" y="361"/></g>
  <g class="east"><use xlink:href="#spark" x="273" y="399"/><use xlink:href="#spark" x="1123" y="72"/></g>
  <g class="planet"><image xlink:href="{planet}" x="489" y="-2" width="722" height="463"/></g>
  <g font-family="Helvetica Neue,Arial,sans-serif">
    <g transform="translate(67 100)">
      <use xlink:href="#spark" y="-7"/>
      <text x="25" fill="#9aece9" font-size="22" font-weight="600" letter-spacing="3.4">NETWORK ENGINEERING</text>
    </g>
    <g transform="translate(56 144) skewX(-6)">
      <path fill="#f5fcff" fill-rule="evenodd" d="M58 0H86V68H101V89H86V115H62V89H2V71ZM62 28 30 68H62Z"/>
      <g fill="url(#ice)" transform="translate(108 28)">
        <use xlink:href="#v"/><use xlink:href="#v" x="90"/><use xlink:href="#v" x="180"/><use xlink:href="#v" x="270"/>
      </g>
    </g>
    <text x="57" y="321" fill="#f1f8ff" font-size="40" letter-spacing="-1.6" font-weight="500">AI agents &amp; security</text>
    <text x="59" y="374" font-size="24" fill="#a9c3e4" font-family="Consolas,Menlo,monospace">@sw-8189</text>
  </g>
</g>
</svg>
'''
