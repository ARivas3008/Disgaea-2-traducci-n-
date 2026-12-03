"""Validate V2 editorial coverage and export a canonical TSV in source order.
Run from any directory: python translation/es/system/VALIDAR_SISTEMA_V2.py
Optional: --output /path/to/merged.tsv. No ROM is modified.
"""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "script/DISGAEA2_System_JP_V3.txt"
HEADER = ["recurso", "registro", "campo", "offset", "japones", "espanol_editorial", "estado"]
LOTS = ["HABIT_ES_V1.tsv"] + [
    f"SISTEMA_ES_V2_lote{x}.tsv" for x in
    ("01", "02", "03", "04", "05", "06a", "06b", "06c", "07a", "07b",
     "07c", "07d", "07e", "08a", "08b", "08c", "08d", "08e", "08f")
]
SOURCE_RE = re.compile(r"^\[([^ ]+) (\d+):(\d+) (0x[0-9A-Fa-f]+)\] (.*)$")
FMT = re.compile(r"%(?:\d+\$)?[-+ #0]*\d*(?:\.\d+)?[sdifuxXc]")
MARKS = re.compile(r"[πЭΞεηヾω〃Джξ￥＃＄§㍉⑪④□○△×∞]")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    src = {}
    for line in SOURCE.read_text(encoding="utf-8-sig").splitlines():
        m = SOURCE_RE.fullmatch(line)
        if m:
            key = m.groups()[:4]
            if key in src:
                raise ValueError(f"Duplicate source key: {key}")
            src[key] = m.group(5)
    assert len(src) == 6108, len(src)
    translated = {}
    for name in LOTS:
        with (HERE / name).open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
            assert next(reader) == HEADER, name
            for row in reader:
                if not row:
                    continue
                assert len(row) == 7, (name, row)
                key = tuple(row[:4])
                assert key not in translated, (name, key)
                assert key in src and row[4] == src[key], (name, key)
                assert row[5].strip(), (name, key)
                assert sorted(FMT.findall(row[4])) == sorted(FMT.findall(row[5])), (name, key, "format")
                assert sorted(MARKS.findall(row[4])) == sorted(MARKS.findall(row[5])), (name, key, "markers")
                translated[key] = row
    assert set(src) == set(translated), (len(src), len(translated))
    print(f"Cobertura editorial: {len(translated)}/{len(src)} (100 %)")
    print("Estados:", dict(Counter(r[6] for r in translated.values())))
    print("Validacion estructural, no certificacion de longitud, fuente, codificacion ni ejecucion.")
    if args.output:
        with args.output.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE)
            writer.writerow(HEADER)
            writer.writerows(translated[k] for k in src)

if __name__ == "__main__":
    main()
