import pytest
from shared.core.timing import validate_interval

def test_duration():
    assert validate_interval(1, 3) == 2

def test_invalid():
    with pytest.raises(ValueError):
        validate_interval(2, 1)
