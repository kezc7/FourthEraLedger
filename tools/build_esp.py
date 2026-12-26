#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Clean-room binary ESL-flagged ESP builder for The Fourth Era Ledger."""

from __future__ import annotations

import glob
import json
import os
import struct
from pathlib import Path

VENDOR_ITEM_BOOK_KYWD = 0x000937A2
ESL_FLAG = 0x00000200
FORM_VERSION_SE = 44
HEDR_VERSION = 1.70


def subrecord(sig: bytes, payload: bytes) -> bytes:
    assert len(sig) == 4
    if len(payload) <= 0xFFFF:
        return sig + struct.pack("<H", len(payload)) + payload
    # Extended-size subrecord via XXXX
    return (
        b"XXXX"
        + struct.pack("<HI", 4, len(payload))
        + sig
        + struct.pack("<H", 0)
        + payload
    )


def record(sig: bytes, form_id: int, flags: int, body: bytes, form_ver: int = FORM_VERSION_SE) -> bytes:
    assert len(sig) == 4
    header = struct.pack("<4sIIIIHH", sig, len(body), flags, form_id, 0, form_ver, 0)
    return header + body


def cstr_cp1252(text: str) -> bytes:
    return text.encode("cp1252") + b"\x00"


def build_book_record(book: dict) -> bytes:
    form_id = int(book["form_id"], 16)
    if not (0x800 <= form_id <= 0xFFF):
        raise ValueError(f"FormID {hex(form_id)} is outside safe ESL range 0x800..0xFFF")

    edid = book["editor_id"]
    title = book["title"]
    model = book["model"]
    text = book["text"].replace("\n", "\r\n")
    value = int(book["value"])
    weight = float(book["weight"])
    inam = int(book["inventory_art"], 16)

    # Standard Skyrim book object bounds (matches Book2CommonGreatWar)
    obnd = struct.pack("<6h", -11, -15, -3, 11, 15, 3)
    # DATA: flags(u8), type(u8), pad(u16), teaches(i32=-1), value(u32), weight(f32)
    data_sub = struct.pack("<BBHiIf", 0, 0, 0, -1, value, weight)

    body = b"".join([
        subrecord(b"EDID", cstr_cp1252(edid)),
        subrecord(b"OBND", obnd),
        subrecord(b"FULL", cstr_cp1252(title)),
        subrecord(b"MODL", cstr_cp1252(model)),
        subrecord(b"DESC", cstr_cp1252(text)),
        subrecord(b"KSIZ", struct.pack("<I", 1)),
        subrecord(b"KWDA", struct.pack("<I", VENDOR_ITEM_BOOK_KYWD)),
        subrecord(b"DATA", data_sub),
        subrecord(b"INAM", struct.pack("<I", inam)),
        subrecord(b"CNAM", b"\x00"),
    ])
    return record(b"BOOK", form_id, 0, body)


def build_esp(books_dir: Path, out_path: Path) -> int:
    files = sorted(glob.glob(str(books_dir / "*.json")))
    if not files:
        raise RuntimeError(f"No book JSON files found in {books_dir}")

    book_records = []
    max_fid = 0x800
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        fid = int(data["form_id"], 16)
        max_fid = max(max_fid, fid)
        book_records.append(build_book_record(data))

    books_payload = b"".join(book_records)
    grup_header = struct.pack("<4sI4sIII", b"GRUP", 24 + len(books_payload), b"BOOK", 0, 0, 0)
    grup = grup_header + books_payload

    hedr = struct.pack("<fII", HEDR_VERSION, len(book_records), max_fid + 1)
    tes4_body = b"".join([
        subrecord(b"HEDR", hedr),
        subrecord(b"CNAM", cstr_cp1252("FourthEraLedger Contributors")),
        subrecord(
            b"SNAM",
            cstr_cp1252("Seven original lore-accurate Fourth Era books distributed via SkyPatcher."),
        ),
        subrecord(b"MAST", cstr_cp1252("Skyrim.esm")),
        subrecord(b"DATA", struct.pack("<Q", 0)),
    ])
    tes4 = record(b"TES4", 0, ESL_FLAG, tes4_body)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(tes4)
        f.write(grup)

    return len(book_records)


def main() -> None:
    repo = Path(__file__).resolve().parent.parent
    books_dir = repo / "books"
    out_path = repo / "dist" / "FourthEraLedger.esp"
    count = build_esp(books_dir, out_path)
    print(f"Built {out_path} ({out_path.stat().st_size} bytes, {count} BOOK records, ESL-flagged FormVersion 44).")


if __name__ == "__main__":
    main()
