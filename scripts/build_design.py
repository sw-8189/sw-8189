"""Rebuild the profile illustrations and the interactive model from source."""
from pathlib import Path

from hero import render_hero, render_model, render_sculpture
from project_art import render_projects

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def main():
    ASSETS.mkdir(exist_ok=True)
    artwork = {
        "hero.svg": render_hero(),
        "sculpture.svg": render_sculpture(),
        **render_projects(),
    }
    for filename, content in artwork.items():
        (ASSETS / filename).write_text(content, encoding="utf-8")
    (ASSETS / "trefoil.stl").write_bytes(render_model())


if __name__ == "__main__":
    main()
