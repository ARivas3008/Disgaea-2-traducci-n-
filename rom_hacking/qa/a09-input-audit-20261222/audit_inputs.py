#!/usr/bin/env python3
"""Audit the structure and identity of supplied differential and ZIP files.
Does not decode a delta, extract archives, modify assets or certify gameplay.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zipfile
from collections import defaultdict

EXPECTED = {f'DL_JP_{i:02d}.EDAT' for i in range(18)}


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def byte(f):
    b = f.read(1)
    if len(b) != 1:
        raise ValueError('Unexpected EOF')
    return b[0]


def vint(f):
    n = 0
    for _ in range(9):
        b = byte(f)
        n = (n << 7) | (b & 127)
        if not b & 128:
            return n
    raise ValueError('Oversized VCDIFF integer')


def audit_delta(path, source_size=None):
    size = path.stat().st_size
    target_size = windows = source_windows = checksum_windows = 0
    with path.open('rb') as f:
        if f.read(4) != b'\xd6\xc3\xc4\x00':
            raise ValueError('Not a supported VCDIFF stream')
        header = byte(f)
        # Deliberately support default-table uncompressed secondary streams only.
        if header & ~4:
            raise ValueError('Unsupported VCDIFF header flags')
        if header & 4:
            length = vint(f)
            if f.tell() + length > size:
                raise ValueError('Truncated application header')
            f.seek(length, 1)
        while f.tell() < size:
            indicator = byte(f)
            if indicator & ~7 or indicator & 3 == 3:
                raise ValueError(f'Invalid window indicator at {f.tell()-1}')
            if indicator & 3:
                segment_len, segment_pos = vint(f), vint(f)
                limit = source_size if indicator & 1 else target_size
                if indicator & 1:
                    source_windows += 1
                if limit is not None and segment_pos + segment_len > limit:
                    raise ValueError('Source segment outside known bounds')
            delta_len = vint(f)
            delta_start = f.tell()
            delta_end = delta_start + delta_len
            if delta_end > size:
                raise ValueError('Truncated delta window')
            target_len = vint(f)
            if target_len == 0:
                raise ValueError('Empty target window')
            if byte(f) != 0:
                raise ValueError('Compressed data section unsupported')
            data_len, instruction_len, address_len = (vint(f) for _ in range(3))
            if indicator & 4:
                if len(f.read(4)) != 4:
                    raise ValueError('Truncated checksum')
                checksum_windows += 1
            if f.tell() + data_len + instruction_len + address_len != delta_end:
                raise ValueError('Section lengths do not match window length')
            f.seek(delta_end)
            target_size += target_len
            windows += 1
        if not windows:
            raise ValueError('No delta windows')
    return {'status': 'STRUCTURE_ONLY', 'file': path.name, 'bytes': size,
            'sha256': sha256(path), 'windows': windows, 'source_windows':source_windows,
            'checksum_windows':checksum_windows, 'declared_target_bytes':target_size,
            'source_bound_bytes':source_size,
            'limitations':'Instructions, source identity, decoded bytes, and checksum correctness are not verified.'}


def audit_dlc(path):
    groups = defaultdict(list)
    rows = []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(names) != len(EXPECTED) or set(names) != EXPECTED:
            raise ValueError('Expected exactly 18 unique DLC filenames; no extra members')
        for name in sorted(names):
            h = hashlib.sha256()
            inf = z.getinfo(name)
            with z.open(inf) as f:
                for block in iter(lambda: f.read(1024*1024), b''):
                    h.update(block) # zipfile checks CRC on reaching EOF
            digest = h.hexdigest()
            groups[digest].append(name)
            rows.append({'id':name, 'sha256':digest, 'bytes':inf.file_size})
    return {'status':'ZIP_CRC_AND_INVENTORY_OK', 'file':path.name, 'sha256':sha256(path),
            'bytes':path.stat().st_size, 'count':len(rows), 'unique_payloads':len(groups),
            'groups':[{'sha256':h, 'members':ids} for h,ids in groups.items()], 'entries':rows,
            'limitations':'Equal hashes prove byte identity, not whether the variant assignment, language, or functionality is correct.'}


def compare_dlc(actual, historical):
    old = {item['id']:item['sha256'] for item in historical['dlc']}
    if len(historical['dlc']) != len(EXPECTED) or set(old) != EXPECTED:
        raise ValueError('Historical manifest missing DLC identities')
    different = [item['id'] for item in actual['entries'] if old[item['id']] != item['sha256']]
    return {'matches_historical':len(EXPECTED)-len(different), 'differs_from_historical':different,
            'historical_label':historical.get('baseline'),
            'limitations':'Historical hashes are claims from a manifest, not reconstructed or runtime-verified bytes.'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--delta',type=Path,required=True)
    p.add_argument('--dlc',type=Path,required=True)
    p.add_argument('--source-size',type=int)
    p.add_argument('--historical',type=Path)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if a.source_size is not None and a.source_size <= 0:
        p.error('--source-size must be positive')
    report={'schema':'a09-input-audit/1','release_status':'BLOCKED_NOT_TESTED',
            'delta':audit_delta(a.delta,a.source_size),'dlc':audit_dlc(a.dlc)}
    if a.historical:
        report['comparison']=compare_dlc(report['dlc'],json.loads(a.historical.read_text()))
    a.out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
