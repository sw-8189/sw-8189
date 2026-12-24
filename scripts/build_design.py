"""Rebuild the profile illustrations and interactive model from source."""
from pathlib import Path

from hero import render_hero
from planet_model import render_model
from project_art import render_projects

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def main():
    ASSETS.mkdir(exist_ok=True)
    artwork = {"hero.svg": render_hero(), **render_projects()}
    for filename, content in artwork.items():
        (ASSETS / filename).write_text(content, encoding="utf-8")
    (ASSETS / "orbit.stl").write_bytes(render_model())


if __name__ == "__main__":
    main()
