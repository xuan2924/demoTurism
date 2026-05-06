from __future__ import annotations

import json
from dataclasses import dataclass
from enum import IntEnum
from functools import lru_cache
from pathlib import Path
from struct import Struct


HEADER_STRUCT = Struct(">BBII")
CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "huffman_table.json"
CURRENT_VERSION = 1


class EncodingMode(IntEnum):
    HUFFMAN = 0
    UTF8_FALLBACK = 1


@dataclass(frozen=True)
class HuffmanCodebook:
    codes: dict[str, str]
    reverse_codes: dict[str, str]


@lru_cache(maxsize=1)
def load_huffman_codebook() -> HuffmanCodebook:
    raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    version = raw.get("version")
    codes = raw.get("codes")
    symbol_count = raw.get("symbolCount")

    if version != CURRENT_VERSION:
        raise ValueError(f"Unsupported Huffman table version: {version}")
    if not isinstance(codes, dict) or not codes:
        raise ValueError("Huffman table codes must be a non-empty object")
    if symbol_count != len(codes):
        raise ValueError("Huffman table symbolCount does not match codes size")

    reverse_codes: dict[str, str] = {}
    for symbol, bitstring in codes.items():
        if not isinstance(symbol, str) or len(symbol) != 1:
            raise ValueError("Each Huffman symbol must be a single character")
        if not isinstance(bitstring, str) or not bitstring or any(bit not in "01" for bit in bitstring):
            raise ValueError(f"Invalid Huffman bitstring for symbol {symbol!r}")
        if bitstring in reverse_codes:
            raise ValueError(f"Duplicate Huffman code detected: {bitstring}")
        reverse_codes[bitstring] = symbol

    sorted_codes = sorted(reverse_codes, key=lambda item: (len(item), item))
    for index, code in enumerate(sorted_codes):
        for longer_code in sorted_codes[index + 1 :]:
            if longer_code.startswith(code):
                raise ValueError(f"Huffman table is not prefix-free: {code} / {longer_code}")

    return HuffmanCodebook(codes=dict(codes), reverse_codes=reverse_codes)


def encode_text_to_binary(text: str) -> bytes:
    if not isinstance(text, str):
        raise TypeError("Text must be a string")

    if text == "":
        return HEADER_STRUCT.pack(CURRENT_VERSION, EncodingMode.HUFFMAN, 0, 0)

    codebook = load_huffman_codebook()
    if any(char not in codebook.codes for char in text):
        payload = text.encode("utf-8")
        return HEADER_STRUCT.pack(
            CURRENT_VERSION,
            EncodingMode.UTF8_FALLBACK,
            len(text),
            0,
        ) + payload

    bitstring = "".join(codebook.codes[char] for char in text)
    payload = _pack_bitstring(bitstring)
    return HEADER_STRUCT.pack(
        CURRENT_VERSION,
        EncodingMode.HUFFMAN,
        len(text),
        len(bitstring),
    ) + payload


def decode_text_from_binary(data: bytes) -> str:
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("Binary payload must be bytes-like")

    payload = bytes(data)
    if len(payload) < HEADER_STRUCT.size:
        raise ValueError("Binary payload is shorter than the Huffman envelope header")

    version, encoding_value, char_count, bit_length = HEADER_STRUCT.unpack(payload[: HEADER_STRUCT.size])
    body = payload[HEADER_STRUCT.size :]

    if version != CURRENT_VERSION:
        raise ValueError(f"Unsupported Huffman envelope version: {version}")

    try:
        encoding = EncodingMode(encoding_value)
    except ValueError as exc:
        raise ValueError(f"Unknown Huffman encoding mode: {encoding_value}") from exc

    if encoding is EncodingMode.UTF8_FALLBACK:
        text = body.decode("utf-8")
        if len(text) != char_count:
            raise ValueError("UTF-8 fallback char_count does not match decoded text")
        if bit_length != 0:
            raise ValueError("UTF-8 fallback payload must use bit_length = 0")
        return text

    if bit_length == 0:
        if char_count == 0 and not body:
            return ""
        raise ValueError("Huffman payload with non-empty content must have bit_length > 0")
    if bit_length > len(body) * 8:
        raise ValueError("Huffman payload bit_length exceeds available payload size")

    codebook = load_huffman_codebook()
    bitstring = _unpack_bitstring(body, bit_length)

    chars: list[str] = []
    cursor = ""
    for bit in bitstring:
        cursor += bit
        symbol = codebook.reverse_codes.get(cursor)
        if symbol is None:
            continue
        chars.append(symbol)
        cursor = ""

    if cursor:
        raise ValueError("Huffman payload ended in the middle of a code")

    text = "".join(chars)
    if len(text) != char_count:
        raise ValueError("Decoded Huffman text length does not match char_count")
    return text


def _pack_bitstring(bitstring: str) -> bytes:
    padded_length = (len(bitstring) + 7) // 8 * 8
    padded_bitstring = bitstring.ljust(padded_length, "0")
    return bytes(int(padded_bitstring[index : index + 8], 2) for index in range(0, padded_length, 8))


def _unpack_bitstring(payload: bytes, bit_length: int) -> str:
    bitstring = "".join(f"{byte:08b}" for byte in payload)
    return bitstring[:bit_length]
