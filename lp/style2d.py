"""Colour palettes for the hand-drawn 2D cartoon look."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Palette:
    name: str
    ink: str
    outline: str
    skin: str
    shadow: str
    highlight: str
    background: tuple
    accents: tuple

PALETTES = {
    "bright": Palette("Bright", "#30243b", "#30243b", "#ffd6ad", "#7863a5", "#fff1c9",
                      ("#78c9e8", "#b6e4c9", "#f7d67a"), ("#f16f68", "#f3a64a", "#75b9e8", "#8bc98a")),
    "pastel": Palette("Pastel", "#514454", "#514454", "#f6d8c8", "#b6a2c7", "#fff7e8",
                      ("#b8d7e8", "#d9c9e8", "#f3d9b8"), ("#e9a6a6", "#eac58c", "#9fc9c0", "#aaa6d5")),
    "warm": Palette("Warm", "#49302b", "#49302b", "#f2c49b", "#a45f55", "#fff0c4",
                    ("#e9a66d", "#f0ca8c", "#c97862"), ("#d85e4e", "#ef9b45", "#7d9b62", "#6f779e")),
    "cool": Palette("Cool", "#26384c", "#26384c", "#c9d9e8", "#596b9b", "#e9f4ff",
                    ("#6b9fbd", "#91b9c9", "#b9c8df"), ("#638fc1", "#8e9ed0", "#6ab7b0", "#d2a7c7")),
    "playful": Palette("Playful", "#342b45", "#342b45", "#ffd5b5", "#8060a8", "#fff6cf",
                       ("#7dcbe1", "#a8d98c", "#f5cf68"), ("#ee6d79", "#f49b45", "#7e9fe5", "#a4c85f")),
}

def get_palette(name="bright"):
    """Return a named palette; raise ValueError for unknown names."""
    try:
        return PALETTES[name.lower()]
    except (KeyError, AttributeError):
        raise ValueError("Unknown palette %r. Available: %s" % (name, ", ".join(sorted(PALETTES))))

def palette_names():
    return tuple(sorted(PALETTES))
