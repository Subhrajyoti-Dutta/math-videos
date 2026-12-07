import numpy as np
from PIL import Image
import pytest
from shared.core.chapter_encoding import EdgeCapture


def test_raw_edge_capture_counts_repeated_frames(tmp_path):
    c=EdgeCapture(12)
    pixels=np.zeros((4,6,4),dtype=np.uint8)
    for value,n in ((10,2),(20,2),(30,5),(40,1),(50,2)):
        pixels[:]=value
        c.observe(pixels,n)
    c.save(tmp_path)
    for edge,expected in (("entry",[10,10,20]),("exit",[40,50,50])):
        for i,value in enumerate(expected,1):
            with Image.open(tmp_path/f"raw_{edge}_{i}.png") as im:
                assert np.all(np.asarray(im)==value)
    with pytest.raises(ValueError):
        c.observe(pixels,1)


def test_incomplete_capture_rejected(tmp_path):
    c=EdgeCapture(10)
    c.observe(np.zeros((4,6,4),dtype=np.uint8),9)
    with pytest.raises(ValueError):
        c.save(tmp_path)
