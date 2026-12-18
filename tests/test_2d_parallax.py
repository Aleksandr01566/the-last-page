import numpy as np
import pytest

from lp.style2d import get_palette, palette_names
from lp.parallax import ParallaxStage, _premultiplied


def test_palette_variants_are_available():
    assert {"bright", "pastel", "warm", "cool", "playful"} <= set(palette_names())
    assert get_palette("bright").ink != get_palette("pastel").ink


def test_unknown_palette_is_rejected():
    with pytest.raises(ValueError):
        get_palette("not-a-palette")


def test_rgb_layer_becomes_opaque_rgba():
    rgba = _premultiplied(np.full((8, 12, 3), 0.5, np.float32))
    assert rgba.shape == (8, 12, 4)
    assert np.allclose(rgba[..., 3], 1.0)


def test_transparent_layer_is_premultiplied():
    image = np.zeros((4, 5, 4), np.float32)
    image[..., :3] = 0.8
    image[..., 3] = 0.5
    rgba = _premultiplied(image)
    assert np.allclose(rgba[..., :3], 0.4)
    assert np.allclose(rgba[..., 3], 0.5)


def test_stage_accepts_multiple_depth_layers():
    stage = ParallaxStage(width=64, height=36)
    plate = np.ones((16, 32, 3), np.float32) * 0.5
    stage.add_layer(plate, depth=3, width=8, height=4, name="far")
    stage.add_layer(plate, depth=-1, width=6, height=3, name="near")
    assert len(stage.layers) == 2
    assert stage.layers[0].depth > stage.layers[1].depth
