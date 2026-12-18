import numpy as np
import pytest

from lp.cartoon_finish import finish_frame


def test_storybook_finish_is_rgb_uint8_and_deterministic():
    y, x = np.mgrid[0:180, 0:320]
    frame = np.stack((x % 256, y % 256, (x + y) % 256), axis=-1).astype(np.uint8)
    a = finish_frame(frame, "storybook", seed=41, quality="draft")
    b = finish_frame(frame, "storybook", seed=41, quality="draft")
    assert a.shape == frame.shape
    assert a.dtype == np.uint8
    assert np.array_equal(a, b)
    assert not np.array_equal(a, frame)


def test_clean_style_is_passthrough():
    frame = np.full((180, 320, 3), 127, np.uint8)
    assert finish_frame(frame, "clean") is frame


def test_unknown_style_is_rejected():
    frame = np.zeros((180, 320, 3), np.uint8)
    with pytest.raises(ValueError):
        finish_frame(frame, "anime")
