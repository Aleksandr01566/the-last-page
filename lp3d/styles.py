"""Named renderer profiles. Anime remains an external, unchanged legacy pipeline."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Style:
    name: str
    outline: bool=False
    ambient: float=0.42
    light_intensity: float=1.0
    supersample: int=1
STYLES={
    "Anime": None,  # Handled by the original The Last Page pipeline.
    "Cartoon 3D": Style("Cartoon 3D",outline=True,ambient=0.48,light_intensity=0.95,supersample=1),
    "Cinematic 3D": Style("Cinematic 3D",outline=False,ambient=0.28,light_intensity=1.25,supersample=2),
}
def get_style(name):
    try: return STYLES[name]
    except KeyError: raise ValueError("Unknown style %r. Choose from: %s"%(name,", ".join(STYLES)))
