
import pytest

from float8 import encode_float, decode_float8, add_float8


def test_encode_zero():
    result = encode_float(0, 1)
    assert result == 0


def test_decode_zero():
    result = decode_float8(0)
    assert result == 0.0


def test_encode_one():
    result = encode_float(1, 1)
    assert result == 88


def test_decode_one():
    result = decode_float8(88)
    assert result == 1.0


def test_add_one_and_one():
    a = encode_float(1, 1)
    b = encode_float(1, 1)
    result = add_float8(a, b)
    assert result == 104


def test_encode_negative_one():
    result = encode_float(-1, 1)
    assert result == 216


def test_decode_negative_one():
    result = decode_float8(216)
    assert result == -1.0


def test_add_opposite_numbers():
    a = encode_float(1, 1)
    b = encode_float(-1, 1)
    result = add_float8(a, b)
    assert result == 0


def test_add_two_and_one():
    a = encode_float(2, 1)
    b = encode_float(1, 1)
    result = add_float8(a, b)
    assert result == 108


def test_add_overflow():
    a = encode_float(4, 1)
    b = encode_float(4, 1)

    with pytest.raises(OverflowError, match="FLOAT OVERFLOW"):
        add_float8(a, b)
