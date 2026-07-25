#!/usr/bin/env python3
"""
Single source of truth sync: living_dex.xlsx -> living_dex_data.json (Shiny)
and living_dex_regular_data.json (regular/non-shiny).

This replaces the old workflow of hand-patching the JSON snapshots whenever
the spreadsheet changed (which is exactly how Poliwrath's shiny catch status
drifted out of sync -- the xlsx was edited directly but nothing regenerated
the JSON from it). Run this any time living_dex.xlsx changes, then rebuild
the HTML viewer from the fresh JSON.

Usage:
    python3 sync_from_xlsx.py [xlsx_path] [sprites_root]

    xlsx_path defaults to ./living_dex.xlsx
    sprites_root defaults to . (expects ./shiny_sprites and ./regular_sprites
    next to it, matching the download scripts' default output dirs)
"""

import json
import os
import re
import sys

import openpyxl

# ---------------------------------------------------------------------------
# Identical filename-construction logic to download_shiny_sprites.py /
# download_regular_sprites.py, duplicated here so the "img" path this script
# writes always matches the filenames those scripts actually produce.
# ---------------------------------------------------------------------------


def clean_form_label(form):
    if form is None:
        return ""
    if isinstance(form, str):
        form = form.strip()
        if not form:
            return ""
        try:
            as_float = float(form)
        except ValueError:
            return form
    else:
        as_float = form
    if as_float in (0.1, 0.5, 1.0):
        return f"{int(as_float * 100)}pct"
    return str(form).strip()


def filename_piece(text):
    text = str(text).strip().lower()
    text = text.replace("♀", "_f").replace("♂", "_m")
    text = text.replace("'", "")
    text = text.replace("!", "exclamation").replace("?", "question")
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_")


# ---------------------------------------------------------------------------
# National dex -> generation. Verified against every row currently in both
# JSON snapshots with zero mismatches (more reliable than bucketing by Box,
# since the regular sheet's box layout does NOT align to single generations
# the way the shiny sheet's does).
# ---------------------------------------------------------------------------

GEN_RANGES = [
    (1, 151, 1), (152, 251, 2), (252, 386, 3), (387, 493, 4),
    (494, 649, 5), (650, 721, 6), (722, 809, 7), (810, 905, 8),
    (906, 1025, 9),
]


def gen_from_dex(dex):
    for lo, hi, g in GEN_RANGES:
        if lo <= dex <= hi:
            return g
    return None


def status_from_caught(caught_in):
    if not caught_in:
        return "missing"
    if str(caught_in).strip().upper() == "X":
        return "unavailable"
    return "caught"


def build_img_path(dex, name, form, gender, sprite_dir, sprite_prefix):
    clean_form = clean_form_label(form)
    parts = [f"{dex:04d}", filename_piece(name)]
    if clean_form:
        parts.append(filename_piece(clean_form))
    base_filename = "_".join(parts) + ".png"

    if gender == "Female":
        female_parts = parts + ["female"]
        female_filename = "_".join(female_parts) + ".png"
        female_path = os.path.join(sprite_dir, female_filename)
        if os.path.exists(female_path):
            return f"{sprite_prefix}/{female_filename}"
    return f"{sprite_prefix}/{base_filename}"


def combine(*parts_with_prefix):
    """Replicate the sheet's TEXTJOIN(", ", TRUE, ...) formula pattern: skip
    any sub-column that's blank/'-', prefix the ones that survive, join with
    ', ', and fall back to '-' if nothing survives at all.
    parts_with_prefix: list of (raw_value, prefix) tuples.
    """
    survivors = []
    for raw, prefix in parts_with_prefix:
        val = "" if raw is None else str(raw).strip()
        if val and val != "—":
            survivors.append(f"{prefix}{val}")
    return ", ".join(survivors) if survivors else "—"


def extract_sheet_shiny(ws, sprite_dir, sprite_prefix):
    """Shiny Living Dex layout: LGPE/SwSh/BDSP/LArceus/SV/LZA are each
    already a single pre-combined column (via in-sheet TEXTJOIN formulas),
    so no further combination is needed here."""
    rows = []
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
        box, pos, dex, name = row[0], row[1], row[2], row[3]
        if name is None:
            continue
        form_raw = row[4]
        gender = row[5] or ""
        caught_in = row[6] or ""
        lgpe, swsh, bdsp, pla, sv, lza = row[7], row[8], row[9], row[10], row[11], row[12]

        clean_form = clean_form_label(form_raw)

        rec = {
            "box": box, "pos": pos, "dex": dex, "name": name,
            "form": clean_form, "gender": gender, "caughtIn": caught_in,
            "status": status_from_caught(caught_in),
            "lgpe": lgpe if lgpe is not None else "—",
            "swsh": swsh if swsh is not None else "—",
            "bdsp": bdsp if bdsp is not None else "—",
            "pla": pla if pla is not None else "—",
            "sv": sv if sv is not None else "—",
            "lza": lza if lza is not None else "—",
            "gen": gen_from_dex(dex),
            "img": build_img_path(dex, name, form_raw, gender, sprite_dir, sprite_prefix),
        }
        rows.append(rec)
    return rows


def extract_sheet_regular(ws, sprite_dir, sprite_prefix):
    """Living Dex layout is more granular -- SwSh, SV, and LZA are each split
    across multiple sub-columns (Galar/IoA/CT, Paldea/Kitakami/Blueberry,
    Legends ZA/ZA Mega Dimension) that must be combined the same way the
    Shiny sheet's formulas do: base area with no prefix, expansion areas
    prefixed with a single letter, joined with ', ', '-' if none present.
    Column layout (0-indexed): 0 Box, 1 Position, 2 Dex, 3 Pokemon, 4 Form,
    5 Gender, 6 Caught In, 7 LGPE, 8 SwSh Galar, 9 SwSh IoA, 10 SwSh CT,
    11 BDSP, 12 LArceus, 13 SV Paldea, 14 SV Kitakami, 15 SV Blueberry,
    16 Legends ZA, 17 ZA Mega Dimension.
    """
    rows = []
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
        box, pos, dex, name = row[0], row[1], row[2], row[3]
        if name is None:
            continue
        form_raw = row[4]
        gender = row[5] or ""
        caught_in = row[6] or ""
        lgpe = row[7]
        bdsp = row[11]
        pla = row[12]
        swsh = combine((row[8], ""), (row[9], "I"), (row[10], "C"))
        sv = combine((row[13], ""), (row[14], "K"), (row[15], "B"))
        lza = combine((row[16], ""), (row[17], "M"))

        clean_form = clean_form_label(form_raw)

        rec = {
            "box": box, "pos": pos, "dex": dex, "name": name,
            "form": clean_form, "gender": gender, "caughtIn": caught_in,
            "status": status_from_caught(caught_in),
            "lgpe": lgpe if lgpe is not None else "—",
            "swsh": swsh,
            "bdsp": bdsp if bdsp is not None else "—",
            "pla": pla if pla is not None else "—",
            "sv": sv,
            "lza": lza,
            "gen": gen_from_dex(dex),
            "img": build_img_path(dex, name, form_raw, gender, sprite_dir, sprite_prefix),
        }
        rows.append(rec)
    return rows


def main():
    xlsx_path = sys.argv[1] if len(sys.argv) > 1 else "living_dex.xlsx"
    sprites_root = sys.argv[2] if len(sys.argv) > 2 else "."

    print(f"Loading {xlsx_path} ...")
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)

    shiny_dir = os.path.join(sprites_root, "shiny_sprites")
    regular_dir = os.path.join(sprites_root, "regular_sprites")

    shiny_rows = extract_sheet_shiny(wb["Shiny Living Dex"], shiny_dir, "shiny_sprites")
    regular_rows = extract_sheet_regular(wb["Living Dex"], regular_dir, "regular_sprites")

    with open("living_dex_data.json", "w", encoding="utf-8") as f:
        json.dump(shiny_rows, f, ensure_ascii=False)
    with open("living_dex_regular_data.json", "w", encoding="utf-8") as f:
        json.dump(regular_rows, f, ensure_ascii=False)

    print(f"Wrote living_dex_data.json: {len(shiny_rows)} rows")
    print(f"Wrote living_dex_regular_data.json: {len(regular_rows)} rows")

    unmatched_gen = [r for r in shiny_rows + regular_rows if r["gen"] is None]
    if unmatched_gen:
        print(f"\nWARNING: {len(unmatched_gen)} rows had no matching generation range:")
        for r in unmatched_gen[:20]:
            print(f"  #{r['dex']:04d} {r['name']} ({r['form'] or 'no form'})")


if __name__ == "__main__":
    main()
