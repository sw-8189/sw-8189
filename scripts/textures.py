"""Deterministic texture maps for the WebGL scene. Requires NumPy, SciPy and Pillow."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def noise(rng, x, y, columns, rows):
    """Periodic along longitude, so a full rotation has no visible seam."""
    samples = rng.standard_normal((rows, columns), dtype=np.float32)
    return map_coordinates(samples, (y * rows, x * columns), order=3, mode="grid-wrap")


def turbulence(rng, x, y, columns, rows, octaves, decay=.55):
    field = np.zeros_like(x)
    for octave in range(octaves):
        scale = 2 ** octave
        field += decay ** octave * noise(rng, x, y, columns * scale, rows * scale)
    return field


def palette(values, stops):
    levels, colors = zip(*stops)
    return np.stack([np.interp(values, levels, channel) for channel in zip(*colors)], axis=-1)


def gas_surface():
    rng = np.random.default_rng(8189)
    y, x = np.indices((1024, 2048), dtype=np.float32)
    x, y = x / 2048, y / 1024
    # Vortices deform the bands in longitude/latitude space.
    for cx, cy, radius, twist in [
        (.52, .56, .055, 4), (.61, .37, .031, -3), (.42, .27, .036, -3.6),
        (.25, .64, .04, 3), (.74, .52, .074, -4.4), (.91, .72, .045, 3.5),
        (.14, .43, .041, -3), (.41, .71, .04, 4.2), (.6, .69, .025, -2),
    ]:
        dx = ((x - cx + .5) % 1 - .5) * 1.5
        dy = y - cy
        angle = twist * np.exp(-(dx*dx + dy*dy) / radius**2)
        x += (dx * (np.cos(angle)-1) - dy * np.sin(angle)) / 1.5
        y += dx * np.sin(angle) + dy * (np.cos(angle)-1)
    swirl = turbulence(rng, x, y, 9, 14, 7, .51)
    warp = turbulence(rng, x + .016*swirl, y + .013*swirl, 19, 28, 6)
    latitude = y + .011*swirl + .0045*warp
    streaks = turbulence(rng, x, latitude, 6, 64, 5, .58)
    bands = turbulence(rng, x, latitude, 3, 12, 4, .61)
    fine = noise(rng, x, latitude, 36, 630)
    value = .52 + .109*bands + .083*streaks + .024*fine + .044*warp
    # The shader maps this luminance field onto the currently selected atmosphere.
    texture = np.clip(np.stack([value, .5 + warp*.16, .5 + fine*.15], axis=-1), 0, 1)
    Image.fromarray((255*texture).astype('uint8')).save(ASSETS / 'clouds.webp', quality=91, method=6)


def starfield():
    rng = np.random.default_rng(47)
    h, w = 1080, 2400
    y, x = np.indices((h, w), dtype=np.float32)
    x, y = x/w, y/h
    # A broken band of dust crosses the frame diagonally, behind the planet.
    density = turbulence(rng, x, y, 6, 4, 8, .66)
    curls = turbulence(rng, x + .022*density, y + .042*density, 9, 5, 8, .62)
    clouds = np.maximum(.13, 1 + density*.42 + curls*.34)
    band = y - .54 + .83*(x-.72) + .046*density
    ribbons = np.exp(-np.square(band/.20)) * clouds
    diffuse = np.exp(-np.square(band/.52)) * clouds
    energy = np.exp(-np.square((x-.75)/.34))
    t = np.clip(.23 + 1.16*(x-.5) + .10*curls + .12*density, 0, 1)
    hues = palette(t, [(0,(14,61,94)), (.32,(37,73,174)), (.7,(81,56,172)), (1,(32,151,169))])
    sky = np.full((h,w,3), [4,8,21], dtype=np.float32)
    sky += (.065 + .935*energy[...,None]) * hues * (.115*diffuse + .18*ribbons)[...,None]
    sky += np.exp(-((x-.65)**2/.032 + (y-.4)**2/.10))[...,None]*[3,21,28]
    sky += rng.normal(0, 1.2, (h,w,1))
    for _ in range(4900):
        px, py = rng.integers(0,w), rng.integers(0,h)
        radius = rng.uniform(.24, .81)
        flux = rng.uniform(.25, .97) * (.50+.5*px/w)
        if rng.random() < .026:
            radius *= 1.65
            flux *= 1.6
        spread = int(np.ceil(6*radius))
        region = np.s_[max(0, py-spread):py+spread+1, max(0, px-spread):px+spread+1]
        dist = ((x[region]*w-px)**2 + (y[region]*h-py)**2) / radius**2
        light = np.exp(-dist*.7) + .12*np.exp(-dist*.085)
        sky[region] += flux * light[...,None] * rng.choice([[204,233,255],[167,193,251],[249,238,255]])
    Image.fromarray(np.clip(sky, 0, 255).astype('uint8')).save(ASSETS / "space.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    gas_surface()
    starfield()
