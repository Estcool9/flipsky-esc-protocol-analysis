"""Read-only raw PE .text section comparison; not semantic similarity."""
import argparse
import hashlib
import itertools
import struct
from pathlib import Path


def text_section(path):
    data = Path(path).read_bytes()
    if len(data) < 64 or data[:2] != b'MZ':
        raise ValueError('not an MZ file')
    pe = struct.unpack_from('<I', data, 60)[0]
    if pe + 24 > len(data) or data[pe:pe+4] != b'PE\0\0':
        raise ValueError('invalid PE header')
    count = struct.unpack_from('<H', data, pe+6)[0]
    opt = struct.unpack_from('<H', data, pe+20)[0]
    start = pe+24+opt
    if start+40*count > len(data):
        raise ValueError('truncated section table')
    for i in range(count):
        pos = start+40*i
        if data[pos:pos+8].rstrip(b'\0') == b'.text':
            virtual, _, raw, offset = struct.unpack_from('<IIII', data, pos+8)
            size = min(virtual, raw)
            if offset+size > len(data):
                raise ValueError('truncated .text section')
            return data[offset:offset+size]
    raise ValueError('missing .text section')


def compare(a, b):
    n = min(len(a), len(b))
    return n, sum(x == y for x, y in zip(a, b)), sum(a[i:i+4096] == b[i:i+4096] for i in range(0, n-4095, 4096))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='+', type=Path)
    args = parser.parse_args()
    rows = [(p, text_section(p)) for p in args.files]
    for p, section in rows:
        print(p.name, len(section), hashlib.sha256(section).hexdigest())
    for (p, a), (q, b) in itertools.combinations(rows, 2):
        n, equal, pages = compare(a, b)
        print(p.name, q.name, 'same-position', equal, 'of', n, 'identical 4KiB pages', pages)


if __name__ == '__main__':
    main()
