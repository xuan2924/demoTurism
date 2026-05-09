from __future__ import annotations

import pytest

from Backend.utils.huffman import (
    CURRENT_VERSION,
    HEADER_STRUCT,
    EncodingMode,
    decode_text_from_binary,
    encode_text_to_binary,
    load_huffman_codebook,
)


def test_huffman_round_trip_with_supported_chars():
    text = "旅行景点，很好看。\nA1"

    payload = encode_text_to_binary(text)

    assert payload[0] == CURRENT_VERSION
    assert payload[1] == EncodingMode.HUFFMAN
    assert decode_text_from_binary(payload) == text


def test_huffman_falls_back_to_utf8_for_unsupported_chars():
    text = "旅行很开心😀"

    payload = encode_text_to_binary(text)

    assert payload[1] == EncodingMode.UTF8_FALLBACK
    assert decode_text_from_binary(payload) == text


def test_huffman_decode_rejects_truncated_header():
    with pytest.raises(ValueError, match="shorter than the Huffman envelope header"):
        decode_text_from_binary(b"\x01\x00")


def test_huffman_decode_rejects_invalid_bit_length():
    payload = HEADER_STRUCT.pack(CURRENT_VERSION, EncodingMode.HUFFMAN, 1, 9) + b"\xff"

    with pytest.raises(ValueError, match="bit_length exceeds available payload size"):
        decode_text_from_binary(payload)


def test_huffman_codebook_is_prefix_free():
    codebook = load_huffman_codebook()

    codes = sorted(codebook.reverse_codes, key=lambda item: (len(item), item))
    for index, code in enumerate(codes):
        for longer_code in codes[index + 1 :]:
            assert not longer_code.startswith(code)
