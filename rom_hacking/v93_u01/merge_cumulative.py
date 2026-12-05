#!/usr/bin/env python3
"""V93-U01: merge the verified N01 candidate with recovered ANM/DLC layers.

No original data is distributed. Use original JP ISO/EDAT and exact N01 build.
Never apply compressed offsets to an already relocated START.
"""
import argparse
import base64
import hashlib
import json
import pathlib
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N01 = HERE.parent / "v93_n01"
ANM = ROOT / "tools/anm/lote07"
PINS = {
    N01 / "NARRATIVE_QA.json": "f060029e31e93272bacc30a1f1329c2a6ee2b4d4",
    ANM / "parche_ANM03_07_FontB_OMITIR_acumulado.json": "ee04e4c7c72015c21a40b867f9c7cc0a1d625cab",
    ANM / "parche_DLC03_ANM_acumulado.json": "53795a43083a9c89a09f0dd0b963a4d506861ae0",
}

def require(test, message):
    if not test:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def pinned_json(path):
    data = path.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    require(blob == PINS[path], "Git blob mismatch: " + str(path))
    return json.loads(data)

def merge_members(original, narrative, graphics):
    """Three-way merge, deliberately conservative at member granularity."""
    require(list(original) == list(narrative) == list(graphics), "Member layout differs")
    merged, report = {}, {}
    for name, old in original.items():
        a, b = narrative[name], graphics[name]
        if a == b:
            result, source = a, "identical" if a != old else "original"
        elif a == old:
            result, source = b, "graphics"
        elif b == old:
            result, source = a, "narrative_system"
        else:
            raise ValueError("Conflicting changes in member: " + name)
        merged[name] = result
        if source != "original":
            report[name] = {"source": source, "original": sha(old),
                            "narrative_system": sha(a), "graphics": sha(b),
                            "merged": sha(result)}
    return merged, report

def apply_xor(old, record, offset, length, key="xor_zlib_base64"):
    require(0 <= offset <= offset + length <= len(old), "XOR range outside source")
    delta = zlib.decompress(base64.b64decode(record[key], validate=True))
    require(len(delta) == length, "XOR length mismatch")
    before = old[offset:offset + length]
    after = bytes(a ^ b for a, b in zip(before, delta))
    require(bytes(a ^ b for a, b in zip(after, delta)) == before, "XOR reverse failed")
    return old[:offset] + after + old[offset + length:]

def range_patch(old, r):
    require(len(old) == r["size"] and sha(old) == r["sha256_original"],
            "Original range hash mismatch: " + r["name"])
    new = apply_xor(old, r, 0, len(old))
    require(sha(new) == r["sha256_modified"], "Patched range hash mismatch")
    return new

def member_bytes(path, entry):
    _, lba, size, _ = entry
    with path.open("rb") as f:
        f.seek(lba * 2048)
        data = f.read(size)
    require(len(data) == size, "Truncated ISO member")
    return data

def stream_hash(path, size, replacements=()):
    """Hash prefix with a set of disjoint virtual replacements."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        cursor = 0
        for offset, data in sorted(replacements):
            require(cursor <= offset <= offset + len(data) <= size, "Overlapping/out-of-bounds range")
            while cursor < offset:
                chunk = f.read(min(4 << 20, offset - cursor))
                require(bool(chunk), "Unexpected EOF")
                h.update(chunk)
                cursor += len(chunk)
            h.update(data)
            cursor += len(data)
            f.seek(cursor)
        while cursor < size:
            chunk = f.read(min(4 << 20, size - cursor))
            require(bool(chunk), "Unexpected EOF")
            h.update(chunk)
            cursor += len(chunk)
    return h.hexdigest()

def verify_graph_iso(path, manifest, entry, rows, pack_entry):
    require(manifest["format"] == "D2-XOR-1", "Wrong graphical ISO format")
    require(path.stat().st_size == manifest["iso_size"], "Wrong original ISO size")
    start_off, start_size = entry[1] * 2048, entry[2]
    old_start = member_bytes(path, entry)
    graphical_start = bytearray(old_start)
    all_ranges, external = [], []
    with path.open("rb") as f:
        end = 0
        for r in sorted(manifest["records"], key=lambda x: x["offset"]):
            off, size = r["offset"], r["size"]
            require(end <= off and size > 0 and off + size <= manifest["iso_size"],
                    "Invalid graphical range")
            end = off + size
            f.seek(off)
            before = f.read(size)
            after = range_patch(before, r)
            all_ranges.append((off, after))
            if start_off <= off and end <= start_off + start_size:
                relative = off - start_off
                graphical_start[relative:relative + size] = after
            else:
                require(any(n not in (entry[0], pack_entry[0]) and
                            l * 2048 <= off and end <= l * 2048 + z
                            for n, l, z, _ in rows),
                        "External range not wholly inside an unchanged ISO member")
                external.append((off, before, after, r["name"]))
    require(stream_hash(path, manifest["iso_size"], all_ranges) ==
            manifest["modified_iso_sha256"], "Historical graphic ISO hash mismatch")
    return old_start, bytes(graphical_start), external

def merge_start(m, guard, original, narrative, graphical, exe):
    require(m.encode(original, m.decode(original), exe) == original,
            "Native original recompression mismatch")
    guard(narrative)
    raw_o, raw_n, raw_g = map(m.decode, (original, narrative, graphical))
    o, n, g = map(m.assets, (raw_o, raw_n, raw_g))
    merged, report = merge_members(o, n, g)
    # Confirm there were no edits to unknown archive header fields.
    require(m.rebuild(raw_o, n) == raw_n, "N01 header changed")
    require(m.rebuild(raw_o, g) == raw_g, "Graphical header changed")
    raw = m.rebuild(raw_o, merged)
    require(m.assets(raw) == merged, "Merged member verification failed")
    require(m.rebuild(raw, o) == raw_o, "Original START reversal failed")
    require(m.rebuild(raw, n) == raw_n, "N01 START reversal failed")
    require(m.rebuild(raw, g) == raw_g, "Graphical START reversal failed")
    result = m.encode(original, raw, exe)
    guard(result)
    require(m.decode(result) == raw, "LZS roundtrip failed")
    return result, report

def get_start(m, edat):
    _, off, length, _ = m.edat_entries(edat)["start_jp.lzs"]
    return edat[off:off + length]

def prepare_dlc(m, guard, original_dir, n01_dir, qa, graphical, exe):
    require(graphical["format"] == "D2-DLC-XOR-2" and
            graphical["game"] == "ULJS00183", "Wrong DLC patch")
    expected = {x["file"]: x["sha256"] for x in qa["edats"]}
    require(len(expected) == 18 and len(graphical["records"]) == 5, "DLC coverage")
    outputs, reports = {}, {}
    for r in graphical["records"]:
        names = r["files"]
        require(bool(names) and not set(names).intersection(outputs) and set(names) <= set(expected),
                "Invalid DLC variant membership")
        old = (original_dir / names[0]).read_bytes()
        require(len(old) == r["size"] and sha(old) == r["sha256_original"], "Original EDAT hash")
        graph = apply_xor(old, r, r["offset"], r["length"])
        require(sha(graph) == r["sha256_modified"], "Graphical EDAT hash")
        native = (n01_dir / names[0]).read_bytes()
        for name in names:
            require((original_dir / name).read_bytes() == old, "Original variant mismatch")
            require((n01_dir / name).read_bytes() == native and sha(native) == expected[name],
                    "N01 variant mismatch")
        os, ns, gs = [get_start(m, b) for b in (old, native, graph)]
        # N01 modifies START only, while graphical EDAT may also alter other members.
        require(m.edat_replace(old, ns) == native, "N01 changed other EDAT resources")
        require(list(m.edat_entries(old)) == list(m.edat_entries(graph)),
                "Graphical EDAT member inventory changed")
        new, report = merge_start(m, guard, os, ns, gs, exe)
        final = m.edat_replace(graph, new)
        require(m.edat_replace(final, gs) == graph, "Graphical EDAT reversal failed")
        require(get_start(m, final) == new, "EDAT START mismatch")
        for name in names:
            outputs[name] = final
        reports[names[0]] = {"files": names, "members": report, "sha256": sha(final)}
    require(set(outputs) == set(expected), "Not all 18 DLC included")
    r = graphical["pbp"]
    require(r["name"] == "PARAM.PBP", "Unexpected PBP path")
    old = (original_dir / "PARAM.PBP").read_bytes()
    require(len(old) == r["size"] and sha(old) == r["sha256_original"] ==
            qa["param_pbp_sha256"], "Original PBP hash")
    require((n01_dir / "PARAM.PBP").read_bytes() == old, "N01 PBP differs")
    pbp = apply_xor(old, r, 0, len(old), "delta_zlib_base64")
    require(sha(pbp) == r["sha256_modified"], "Graphical PBP hash")
    outputs["PARAM.PBP"] = pbp
    return outputs, reports

def main():
    require(__debug__, "Do not run Python with -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("iso", type=pathlib.Path)
    p.add_argument("original_dlc", type=pathlib.Path)
    p.add_argument("n01", type=pathlib.Path, help="Exact output directory of apply_narrative.py")
    p.add_argument("output", type=pathlib.Path)
    a = p.parse_args()
    sys.path.insert(0, str(N01))
    import apply_narrative as n01
    m, s02 = n01.m, n01.s02
    qa, graph, dlc = [pinned_json(path) for path in PINS]
    require(not a.output.exists(), "Output already exists")
    require(m.file_sha(a.iso) == m.ISO_SHA == graph["iso_sha256"], "Wrong original ISO")
    ni = a.n01 / "V93_N01_TEST.iso"
    require(m.file_sha(ni) == qa["iso"]["sha256"], "Wrong N01 ISO")
    _, se, rows = m.extract_iso(a.iso)
    pe = next(x for x in rows if x[0].endswith("/SCRIPTPACK.DAT"))
    nr = {x[0]: x for x in m.iso_members(ni)}
    require(set(nr) == {x[0] for x in rows}, "N01 ISO member inventory")
    require(all(nr[x[0]] == x for x in rows if x[0] not in (se[0], pe[0])),
            "Unexpected N01 ISO relocation")
    old, gs, external = verify_graph_iso(a.iso, graph, se, rows, pe)
    ns = member_bytes(ni, nr[se[0]])
    pack = member_bytes(ni, nr[pe[0]])
    require(sha(ns) == qa["system_plus_narrative"]["base"]["sha256"], "N01 START hash")
    with tempfile.TemporaryDirectory() as tmp:
        exe = pathlib.Path(tmp) / "compress"
        subprocess.run(["g++", "-O3", "-std=c++17", str(n01.S02 / "compress.cpp"),
                        "-o", str(exe)], check=True)
        start, members = merge_start(m, s02.guard, old, ns, gs, exe)
        outputs, variants = prepare_dlc(m, s02.guard, a.original_dlc, a.n01 / "DLC",
                                       qa, dlc, exe)
    # Stage privately in same filesystem; publish only after every check succeeds.
    with tempfile.TemporaryDirectory(dir=a.output.parent) as tmp:
        stage = pathlib.Path(tmp) / "result"
        stage.mkdir()
        dst = stage / "V93_U01_TEST.iso"
        iso = n01.relocate_many(a.iso, dst, {se[0]: start, pe[0]: pack})
        with dst.open("r+b") as f:
            for off, before, after, name in external:
                f.seek(off)
                require(f.read(len(before)) == before, "External N01 collision: " + name)
                f.seek(off)
                f.write(after)
                f.seek(off)
                require(f.read(len(after)) == after, "External write verification")
        final_rows = {x[0]: x for x in m.iso_members(dst)}
        require(member_bytes(dst, final_rows[se[0]]) == start and
                member_bytes(dst, final_rows[pe[0]]) == pack, "Relocated member mismatch")
        # Restore just the changed original-prefix ranges to verify the entire original ISO.
        restore = [(off, before) for off, before, _, _ in external]
        with a.iso.open("rb") as f:
            for off, length in ((16 * 2048 + 80, 8), (se[3] + 2, 16), (pe[3] + 2, 16)):
                f.seek(off)
                restore.append((off, f.read(length)))
        require(stream_hash(dst, a.iso.stat().st_size, restore) == m.ISO_SHA,
                "Final ISO original-prefix reversal failed")
        (stage / "DLC").mkdir()
        for name, data in outputs.items():
            (stage / "DLC" / name).write_bytes(data)
        report = {"version": "V93-U01", "runtime_certified": False,
                  "historical_narrative_merged": False,
                  "iso": {**iso, "sha256": m.file_sha(dst), "reverse_exact": True},
                  "base_members": members, "external_graphical_ranges": len(external),
                  "dlc_variants": variants, "edats": 18,
                  "param_pbp_sha256": sha(outputs["PARAM.PBP"])}
        (stage / "QA.json").write_text(json.dumps(report, indent=2) + "\n")
        require(not a.output.exists(), "Output appeared during compilation")
        stage.rename(a.output)
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
