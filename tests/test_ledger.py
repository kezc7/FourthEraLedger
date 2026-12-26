#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Automated binary ESP, prose hygiene, and real Skyrim.esm cross-reference tests."""

from __future__ import annotations

import re
import struct
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ESP_PATH = REPO / "dist" / "FourthEraLedger.esp"
SKYRIM_ESM = Path(r"G:\modlists\JOJ\Stock Game\Data\Skyrim.esm")
LL_INI = REPO / "skypatcher" / "leveledList" / "FourthEraLedger" / "FourthEraLedger.esp.ini"
CONT_INI = REPO / "skypatcher" / "container" / "FourthEraLedger" / "FourthEraLedger.esp.ini"


def parse_subrecords(data: bytes) -> list[tuple[bytes, bytes]]:
    pos = 0
    subs = []
    while pos + 6 <= len(data):
        sig = data[pos : pos + 4]
        length = struct.unpack("<H", data[pos + 4 : pos + 6])[0]
        pos += 6
        if sig == b"XXXX" and length == 4:
            big_len = struct.unpack("<I", data[pos : pos + 4])[0]
            pos += 4
            sig = data[pos : pos + 4]
            pos += 6
            subs.append((sig, data[pos : pos + big_len]))
            pos += big_len
        else:
            subs.append((sig, data[pos : pos + length]))
            pos += length
    if pos != len(data):
        raise AssertionError(f"Trailing bytes in subrecords: {len(data) - pos}")
    return subs


def parse_plugin_records(path: Path) -> tuple[dict, dict[int, tuple[bytes, list[tuple[bytes, bytes]]]]]:
    raw = path.read_bytes()
    tes4_sig, tes4_sz, tes4_flags, _, _, tes4_fver, _ = struct.unpack("<4sIIIIHH", raw[:24])
    assert tes4_sig == b"TES4"
    tes4_subs = parse_subrecords(raw[24 : 24 + tes4_sz])
    header = {
        "flags": tes4_flags,
        "form_version": tes4_fver,
        "subs": tes4_subs,
    }
    records: dict[int, tuple[bytes, list[tuple[bytes, bytes]]]] = {}
    pos = 24 + tes4_sz
    while pos < len(raw):
        sig = raw[pos : pos + 4]
        sz = struct.unpack("<I", raw[pos + 4 : pos + 8])[0]
        if sig == b"GRUP":
            pos += 24
        else:
            _, fid, _, fver, _ = struct.unpack("<IIIII", raw[pos + 8 : pos + 24] + b"\x00\x00\x00\x00")
            fver_actual = struct.unpack("<H", raw[pos + 20 : pos + 22])[0]
            assert fver_actual == 44, f"Expected FormVersion 44, got {fver_actual}"
            subs = parse_subrecords(raw[pos + 24 : pos + 24 + sz])
            records[fid] = (sig, subs)
            pos += 24 + sz
    return header, records


def collect_skyrim_form_sigs(esm_path: Path, wanted_ids: set[int]) -> dict[int, bytes]:
    found: dict[int, bytes] = {}
    with open(esm_path, "rb") as f:
        f.seek(0, 2)
        fsize = f.tell()
        f.seek(0)
        hdr = f.read(24)
        f.seek(struct.unpack("<I", hdr[4:8])[0], 1)

        def walk(end_pos: int) -> None:
            while f.tell() < end_pos:
                rh = f.read(24)
                if len(rh) < 24:
                    break
                sig = rh[:4]
                sz = struct.unpack("<I", rh[4:8])[0]
                if sig == b"GRUP":
                    gtype = struct.unpack("<I", rh[12:16])[0]
                    label = rh[8:12]
                    gend = f.tell() - 24 + sz
                    if gtype == 0 and label not in {b"STAT", b"LVLI", b"CONT", b"KYWD"}:
                        f.seek(gend)
                    else:
                        walk(gend)
                else:
                    fid = struct.unpack("<I", rh[12:16])[0]
                    if fid in wanted_ids:
                        found[fid] = sig
                    f.seek(sz, 1)

        walk(fsize)
    return found


class FourthEraLedgerTests(unittest.TestCase):
    def test_esp_structure_and_books(self) -> None:
        self.assertTrue(ESP_PATH.exists(), "FourthEraLedger.esp not built")
        header, records = parse_plugin_records(ESP_PATH)
        self.assertEqual(header["form_version"], 44)
        self.assertTrue(header["flags"] & 0x00000200, "Must carry ESL flag")
        self.assertFalse(header["flags"] & 0x00000080, "Must not be localized")

        masters = [v.rstrip(b"\x00").decode("cp1252") for k, v in header["subs"] if k == b"MAST"]
        self.assertEqual(masters, ["Skyrim.esm"])

        self.assertEqual(len(records), 7)
        for fid, (sig, subs) in records.items():
            self.assertEqual(sig, b"BOOK")
            self.assertGreaterEqual(fid, 0x800)
            self.assertLessEqual(fid, 0xFFF)
            submap = {k: v for k, v in subs}
            for req in (b"EDID", b"OBND", b"FULL", b"MODL", b"DESC", b"KSIZ", b"KWDA", b"DATA", b"INAM"):
                self.assertIn(req, submap)
            self.assertEqual(len(submap[b"OBND"]), 12)
            self.assertEqual(len(submap[b"DATA"]), 16)
            flags, btype, _, teaches, value, weight = struct.unpack("<BBHiIf", submap[b"DATA"])
            self.assertEqual(flags, 0)
            self.assertEqual(btype, 0)
            self.assertEqual(teaches, -1)
            self.assertGreater(value, 0)
            self.assertAlmostEqual(weight, 1.0, places=3)
            self.assertEqual(struct.unpack("<I", submap[b"KWDA"])[0], 0x000937A2)

            desc = submap[b"DESC"].rstrip(b"\x00").decode("cp1252")
            self.assertGreater(len(desc), 1200)
            self.assertIn("[pagebreak]", desc)
            self.assertEqual(desc.count("<p "), desc.count("</p>"))
            self.assertEqual(desc.count("<b>"), desc.count("</b>"))
            self.assertEqual(desc.count("<i>"), desc.count("</i>"))

    def test_skypatcher_inis_and_real_skyrim_esm_refs(self) -> None:
        _, records = parse_plugin_records(ESP_PATH)
        our_book_ids = set(records.keys())
        self.assertTrue(SKYRIM_ESM.exists(), "Read-only Skyrim.esm not found")

        wanted_skyrim: set[int] = {0x000937A2}  # VendorItemBook KYWD
        expected_sigs: dict[int, bytes] = {0x000937A2: b"KYWD"}

        for _, (_, subs) in records.items():
            inam = struct.unpack("<I", dict(subs)[b"INAM"])[0]
            wanted_skyrim.add(inam)
            expected_sigs[inam] = b"STAT"

        # Check UTF-8 without BOM + SkyPatcher 8.0.1 syntax
        for ini_path, filter_key, op_key, target_sig in (
            (LL_INI, "filterByLLs", "addOnceToLLs", b"LVLI"),
            (CONT_INI, "filterByContainers", "addOnceToContainers", b"CONT"),
        ):
            raw = ini_path.read_bytes()
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), f"{ini_path} must not have UTF-8 BOM")
            lines = [ln.strip() for ln in raw.decode("utf-8").splitlines() if ln.strip() and not ln.strip().startswith(";")]
            self.assertGreater(len(lines), 0)
            for ln in lines:
                self.assertIn(f"{filter_key}=", ln)
                self.assertIn(f":{op_key}=", ln)
                m = re.match(rf"^{filter_key}=Skyrim\.esm\|([0-9A-Fa-f]+):{op_key}=(.+)$", ln)
                self.assertIsNotNone(m, f"Bad SkyPatcher line: {ln}")
                target_id = int(m.group(1), 16)
                wanted_skyrim.add(target_id)
                expected_sigs[target_id] = target_sig
                for entry in m.group(2).split(","):
                    parts = entry.split("~")
                    self.assertTrue(parts[0].startswith("FourthEraLedger.esp|"))
                    bid = int(parts[0].split("|")[1], 16)
                    self.assertIn(bid, our_book_ids)
                    if target_sig == b"LVLI":
                        self.assertEqual(len(parts), 3)
                    else:
                        self.assertEqual(len(parts), 2)

        actual_sigs = collect_skyrim_form_sigs(SKYRIM_ESM, wanted_skyrim)
        for fid, exp in expected_sigs.items():
            self.assertIn(fid, actual_sigs, f"Skyrim.esm|{fid:08X} not found!")
            self.assertEqual(actual_sigs[fid], exp, f"Skyrim.esm|{fid:08X} expected {exp}, got {actual_sigs[fid]}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
