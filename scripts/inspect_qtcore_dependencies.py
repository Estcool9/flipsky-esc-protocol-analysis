"""Identify the QtCore dependency shipped in the exact 15 Flipsky distributions.

Static selective extraction, hashes, symbols, instructions and version metadata.
No extracted library is executed. Requires Capstone, pefile and existing 7-Zip /
reviewed EVB extractor for the desktop containers. Existing equal outputs are
verified, never replaced. A fresh --extraction-root reproduces extraction.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import plistlib
import re
import struct
import subprocess
import sys

import capstone
import pefile

CORPUS_SHA = 'a95d06b7049ffb95b65036b823b259e5a5d1ac5a647c0c2862564d564aab6c77'
EVB_EXTRACTOR_SHA = '735b7f5bf85207ef41f57906c5b3c25a2005c5980b481be8df07bfcbb613ac3e'
MAX_LIBRARY = 16 * 1024 * 1024


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save_equal(path, data):
    if len(data) > MAX_LIBRARY:
        raise ValueError('selected library exceeds bound')
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.is_symlink() or path.read_bytes() != data:
            raise ValueError('existing output differs: ' + str(path))
    else:
        with path.open('xb') as f:
            f.write(data)
        path.chmod(0o444)


def cstring(b, off):
    end = b.find(b'\0', off, off + 128)
    if end < off:
        raise ValueError('unterminated bounded version string')
    return b[off:end].decode('ascii')


def disassemble(b, va, arch, mode, stop_at_ret=True):
    result = []
    for i in capstone.Cs(arch, mode).disasm(b, va):
        result.append({'va': hex(i.address), 'size': i.size,
                       'mnemonic': i.mnemonic, 'operands': i.op_str})
        if stop_at_ret and (i.mnemonic == 'ret' or (i.mnemonic == 'bx' and i.op_str == 'lr')
                            or (i.mnemonic == 'pop' and 'pc' in i.op_str)):
            break
    return result


def symbol_record(b, name, va, size, offset, arch, mode):
    code = b[offset:offset + min(size, 128)]
    ins = disassemble(code, va, arch, mode)
    return {'symbol': name, 'va': hex(va), 'declared_size': size,
            'file_offset': hex(offset), 'bounded_bytes_hex': code.hex(),
            'bounded_sha256': sha(code), 'instructions': ins}


def elf_identity(b):
    if b[:4] != b'\x7fELF' or b[5] != 1:
        raise ValueError('expected little-endian ELF')
    bits, machine = b[4], struct.unpack_from('<H', b, 18)[0]
    if bits == 2:
        so = struct.unpack_from('<Q', b, 40)[0]
        ss, sn = struct.unpack_from('<HH', b, 58)
        sf, syf = '<IIQQQQIIQQ', '<IBBHQQ'
    elif bits == 1:
        so = struct.unpack_from('<I', b, 32)[0]
        ss, sn = struct.unpack_from('<HH', b, 46)
        sf, syf = '<IIIIIIIIII', '<IIIBBH'
    else:
        raise ValueError('unsupported ELF class')
    sections = [struct.unpack_from(sf, b, so + i * ss) for i in range(sn)]

    def loc(va, length=1):
        matches = [s[4] + va - s[3] for s in sections
                   if s[1] != 8 and s[3] <= va and va + length <= s[3] + s[5]]
        if len(matches) != 1:
            raise ValueError('ambiguous ELF address: ' + hex(va))
        return matches[0]

    symbols = {}
    for s in sections:
        if s[1] != 11:
            continue
        st = sections[s[6]]
        strings = b[st[4]:st[4] + st[5]]
        for off in range(s[4], s[4] + s[5], s[9]):
            sym = struct.unpack_from(syf, b, off)
            no = sym[0]
            name = strings[no:strings.index(b'\0', no)].decode()
            if name in ('qVersion', '_ZN12QLibraryInfo7versionEv'):
                symbols[name] = (sym[4], sym[5]) if bits == 2 else (sym[1], sym[2])
    if set(symbols) != {'qVersion', '_ZN12QLibraryInfo7versionEv'}:
        raise ValueError('required version symbols missing')
    qva, size = symbols['qVersion']
    va = qva & ~1 if machine == 40 else qva
    off = loc(va, size)
    raw = b[off:off + size]
    if machine == 183:
        adrp, add, ret = struct.unpack('<3I', raw)
        if (adrp & 0x9f00001f) != 0x90000000 or (add & 0xffc003ff) != 0x91000000 or ret != 0xd65f03c0:
            raise ValueError('unsupported ARM64 qVersion pattern')
        imm = (((adrp >> 5) & 0x7ffff) << 2) | ((adrp >> 29) & 3)
        if imm & (1 << 20):
            imm -= 1 << 21
        target = (va & ~0xfff) + (imm << 12) + ((add >> 10) & 0xfff)
        arch, mode = capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM
        formula = 'ADRP page + ADD immediate, returned in X0'
    elif machine == 40:
        if raw[:6] != bytes.fromhex('014878447047') or not qva & 1:
            raise ValueError('unsupported Thumb qVersion pattern')
        literal_va = ((va + 4) & ~3) + 4
        literal = struct.unpack_from('<I', b, loc(literal_va, 4))[0]
        target = va + 6 + literal
        arch, mode = capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB
        formula = 'LDR literal at aligned PC+4; ADD architectural PC at second instruction; BX LR'
    elif machine == 62:
        if len(raw) != 8 or raw[:3] != bytes.fromhex('488d05') or raw[-1] != 0xc3:
            raise ValueError('unsupported x86-64 qVersion pattern')
        target = va + 7 + struct.unpack_from('<i', raw, 3)[0]
        arch, mode = capstone.CS_ARCH_X86, capstone.CS_MODE_64
        formula = 'RIP-relative LEA into RAX; RET'
    elif machine == 3:
        if len(raw) != 28 or raw[:14] != bytes.fromhex('5589e583e4fce8000000005881c0') or raw[18:20] != b'\x8d\x80':
            raise ValueError('unsupported i386 PIC qVersion pattern')
        target = (va + 11 + struct.unpack_from('<I', raw, 14)[0] + struct.unpack_from('<i', raw, 20)[0]) & 0xffffffff
        arch, mode = capstone.CS_ARCH_X86, capstone.CS_MODE_32
        formula = 'CALL next; POP EAX; ADD relocation-base constant; LEA displacement; RET'
    else:
        raise ValueError('unsupported ELF machine')
    poff = loc(target, 1)
    version = cstring(b, poff)
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('resolved qVersion target is not a version')
    ev = symbol_record(b, 'qVersion', va, size, off, arch, mode)
    ev.update({'symbol_value': hex(qva), 'static_return_resolution': formula,
               'returned_string_va': hex(target), 'returned_string_file_offset': hex(poff),
               'returned_string': version, 'returned_string_bytes_hex': b[poff:poff+len(version)+1].hex()})
    lv, ls = symbols['_ZN12QLibraryInfo7versionEv']
    lv = lv & ~1 if machine == 40 else lv
    libinfo = symbol_record(b, '_ZN12QLibraryInfo7versionEv', lv, ls, loc(lv, ls), arch, mode)
    return {'format': 'ELF', 'bits': 64 if bits == 2 else 32, 'machine': machine,
            'version_status': 'statically-resolved exported qVersion return',
            'reported_version': version, 'qVersion': ev, 'QLibraryInfo_version': libinfo}


def pe_identity(b):
    pe = pefile.PE(data=b)
    base = pe.OPTIONAL_HEADER.ImageBase
    sym = next(x for x in pe.DIRECTORY_ENTRY_EXPORT.symbols if x.name == b'qVersion')
    if sym.forwarder:
        raise ValueError('qVersion is forwarded')
    off = pe.get_offset_from_rva(sym.address)
    raw = b[off:off + 6]
    if raw[0] != 0xb8 or raw[-1] != 0xc3:
        raise ValueError('unsupported PE qVersion pattern')
    target = struct.unpack_from('<I', raw, 1)[0]
    poff = pe.get_offset_from_rva(target - base)
    version = cstring(b, poff)
    ev = symbol_record(b, 'qVersion', base + sym.address, 6, off, capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    ev.update({'rva': hex(sym.address), 'static_return_resolution': 'MOV EAX, immediate VA; RET',
               'returned_string_va': hex(target), 'returned_string_file_offset': hex(poff),
               'returned_string': version, 'returned_string_bytes_hex': b[poff:poff+len(version)+1].hex()})
    strings = {}
    for block in getattr(pe, 'FileInfo', []):
        for entry in block:
            for table in getattr(entry, 'StringTable', []):
                strings.update({k.decode(): v.decode() for k, v in table.entries.items()})
    fixed = []
    for v in getattr(pe, 'VS_FIXEDFILEINFO', []):
        fixed.append({'file_version': [v.FileVersionMS >> 16, v.FileVersionMS & 65535,
                                       v.FileVersionLS >> 16, v.FileVersionLS & 65535],
                      'product_version': [v.ProductVersionMS >> 16, v.ProductVersionMS & 65535,
                                          v.ProductVersionLS >> 16, v.ProductVersionLS & 65535]})
    lv = next(x for x in pe.DIRECTORY_ENTRY_EXPORT.symbols if x.name == b'_ZN12QLibraryInfo7versionEv')
    libinfo = symbol_record(b, lv.name.decode(), base + lv.address, 11,
                           pe.get_offset_from_rva(lv.address), capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    return {'format': 'PE32', 'machine': pe.FILE_HEADER.Machine, 'preferred_image_base': hex(base),
            'version_status': 'statically-resolved exported qVersion return plus PE version resources',
            'reported_version': version, 'qVersion': ev, 'QLibraryInfo_version': libinfo,
            'version_resource_strings': strings, 'version_resource_fixed': fixed}


def macho_identity(b, plist):
    header = struct.unpack_from('<IiiIIIII', b)
    if header[0] != 0xfeedfacf or header[1] != 0x1000007:
        raise ValueError('expected little-endian x86-64 Mach-O')
    off, segments, symtab, dylib = 32, [], None, None
    for _ in range(header[4]):
        cmd, size = struct.unpack_from('<II', b, off)
        if cmd == 0x19:
            segments.append(struct.unpack_from('<4Q', b, off + 24))
        elif cmd == 2:
            symtab = struct.unpack_from('<4I', b, off + 8)
        elif cmd == 0xd:
            no, stamp, current, compat = struct.unpack_from('<4I', b, off + 8)
            dylib = {'name': cstring(b, off + no), 'current_version': [current >> 16, (current >> 8) & 255, current & 255],
                     'compatibility_version': [compat >> 16, (compat >> 8) & 255, compat & 255]}
        off += size

    def loc(va, n=1):
        found = [fo + va - vm for vm, vs, fo, fs in segments if vm <= va and va + n <= vm + fs]
        if len(found) != 1:
            raise ValueError('ambiguous Mach-O address')
        return found[0]

    so, count, sto, length = symtab
    strings = b[sto:sto + length]
    symbols = {}
    for i in range(count):
        no, typ, sect, desc, va = struct.unpack_from('<IBBHQ', b, so + 16 * i)
        name = strings[no:strings.index(b'\0', no)].decode()
        if name in ('_qVersion', '__ZN12QLibraryInfo7versionEv'):
            symbols[name] = va
    va = symbols['_qVersion']
    ev = symbol_record(b, '_qVersion', va, 13, loc(va, 13), capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    raw = bytes.fromhex(ev['bounded_bytes_hex'])
    if raw[:7] != bytes.fromhex('554889e5488d05') or raw[-2:] != b'\x5d\xc3':
        raise ValueError('unsupported Mach-O qVersion pattern')
    target = va + 11 + struct.unpack_from('<i', raw, 7)[0]
    poff = loc(target)
    version = cstring(b, poff)
    ev.update({'static_return_resolution': 'RIP-relative LEA into RAX; frame teardown; RET',
               'returned_string_va': hex(target), 'returned_string_file_offset': hex(poff),
               'returned_string': version, 'returned_string_bytes_hex': b[poff:poff+len(version)+1].hex()})
    lv = symbols['__ZN12QLibraryInfo7versionEv']
    libinfo = symbol_record(b, '__ZN12QLibraryInfo7versionEv', lv, 16, loc(lv, 16), capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    return {'format': 'Mach-O64', 'cpu_type': header[1], 'version_status': 'statically-resolved qVersion symbol return plus framework metadata',
            'reported_version': version, 'qVersion': ev, 'QLibraryInfo_version': libinfo,
            'framework_plist': plistlib.loads(plist), 'LC_ID_DYLIB': dylib}


def collect(args):
    import zipfile
    corpus_bytes = args.corpus.read_bytes()
    if sha(corpus_bytes) != CORPUS_SHA:
        raise ValueError('unexpected corpus inventory')
    corpus = json.loads(corpus_bytes)
    args.extraction_root.mkdir(parents=True, exist_ok=True)
    rows = []
    for a in corpus['artifacts']:
        source = Path(a['local_path'])
        source_bytes = source.read_bytes()
        if len(source_bytes) != a['size_bytes'] or sha(source_bytes) != a['sha256']:
            raise ValueError('container identity mismatch')
        origin = {'distribution_id': a['artifact_id'], 'container_path': str(source),
                  'container_sha256': a['sha256'], 'container_size_bytes': len(source_bytes)}
        dest = args.extraction_root / a['artifact_id']
        if a['kind'] == 'apk_zip':
            with zipfile.ZipFile(source) as z:
                selected = [x for x in a['apk']['entries'] if re.fullmatch(r'lib/[^/]+/libQt5Core_[^/]+\.so', x['name'])]
                for entry in selected:
                    b = z.read(entry['name'])
                    if len(b) != entry['size_bytes'] or sha(b) != entry['sha256']:
                        raise ValueError('APK member differs from inventory')
                    path = dest / entry['name']
                    save_equal(path, b)
                    rows.append({**origin, 'member_path': entry['name'], 'extracted_path': str(path),
                                 'abi': entry['abi'], 'sha256': sha(b), 'size_bytes': len(b),
                                 'extraction_method': 'zipfile exact member read', **elf_identity(b)})
        elif a['kind'] == 'pe':
            if sha(args.evb_extractor.read_bytes()) != EVB_EXTRACTOR_SHA:
                raise ValueError('EVB extractor differs from reviewed source')
            if not dest.exists():
                subprocess.run([sys.executable, str(args.evb_extractor), str(source), str(dest),
                                '--sha256', a['sha256'], '--reader-directory', str(args.evb_extractor.parent),
                                '--select', 'Qt5Core.dll'], capture_output=True, check=True, timeout=120)
            manifest_path = dest / 'extraction-manifest.json'
            mb = manifest_path.read_bytes()
            manifest = json.loads(mb)
            if manifest['source']['sha256'] != a['sha256'] or len(manifest['extracted']) != 1:
                raise ValueError('EVB extraction provenance mismatch')
            entry = manifest['extracted'][0]
            if entry['relative_path'] != 'Qt5Core.dll':
                raise ValueError('wrong selected EVB member')
            path = dest / 'files' / 'Qt5Core.dll'
            b = path.read_bytes()
            if sha(b) != entry['sha256'] or len(b) != entry['size_bytes']:
                raise ValueError('EVB member digest mismatch')
            node = next(n for n in manifest['nodes'] if n['relative_path'] == 'Qt5Core.dll')
            rows.append({**origin, 'member_path': 'Qt5Core.dll', 'extracted_path': str(path),
                         'sha256': sha(b), 'size_bytes': len(b),
                         'extraction_method': 'reviewed EVB extractor --select Qt5Core.dll',
                         'extraction_manifest': {'path': str(manifest_path), 'sha256': sha(mb)},
                         'evb_node': node, 'reader_versions': manifest['reader_versions'], **pe_identity(b)})
        elif a['kind'] == 'dmg_udif':
            version = a['artifact_id'].split('-')[1]
            lp = Path('/data/analysis/extracted') / ('macos-' + version + '-20261204') / 'archive-listing.txt'
            listing = lp.read_bytes()
            selected = []
            for part in listing.decode().replace('\r\n', '\n').split('\n\n'):
                row = dict(x.split(' = ', 1) for x in part.splitlines() if ' = ' in x)
                name = row.get('Path', '')
                if ('/QtCore.framework/Versions/5/' in name and
                    (name.endswith('/QtCore') or name.endswith('/Resources/Info.plist')) and
                    row.get('Mode', '').startswith('-') and row.get('Alternate Stream') != '+'):
                    p = PurePosixPath(name)
                    if p.is_absolute() or '..' in p.parts or '\n' in name or '\r' in name:
                        raise ValueError('unsafe archive member')
                    selected.append(row)
            if len(selected) != 2:
                raise ValueError('unexpected QtCore framework member count')
            records = []
            for row in selected:
                name = row['Path']
                if int(row['Size']) > MAX_LIBRARY:
                    raise ValueError('framework member exceeds bound')
                b = subprocess.run(['7z', 'x', '-so', '-spd', '--', str(source), name],
                                   capture_output=True, check=True, timeout=45).stdout
                if len(b) != int(row['Size']):
                    raise ValueError('DMG member size mismatch')
                path = dest / ('QtCore' if name.endswith('/QtCore') else 'Info.plist')
                save_equal(path, b)
                records.append({'member_path': name, 'extracted_path': str(path),
                                'sha256': sha(b), 'size_bytes': len(b)})
            binary = next(x for x in records if x['member_path'].endswith('/QtCore'))
            info = next(x for x in records if x['member_path'].endswith('/Info.plist'))
            rows.append({**origin, **binary, 'extraction_method': '7z x -so -spd exact regular members',
                         'framework_metadata_member': info, 'archive_listing': {'path': str(lp), 'sha256': sha(listing)},
                         **macho_identity(Path(binary['extracted_path']).read_bytes(), Path(info['extracted_path']).read_bytes())})
    return {'schema_version': 1, 'date': '2026-12-05',
            'corpus_inventory': {'path': str(args.corpus), 'sha256': CORPUS_SHA},
            'evb_extractor': {'path': str(args.evb_extractor), 'sha256': EVB_EXTRACTOR_SHA},
            'libraries': rows, 'summary': {'distributions': len(corpus['artifacts']),
                'qtcore_occurrences': len(rows), 'distinct_qtcore_sha256': len({r['sha256'] for r in rows}),
                'reported_versions': sorted({r['reported_version'] for r in rows}),
                'unresolved_qVersion': 0},
            'limitations': ['Versions are self-reported by shipped binary code and metadata, not upstream authenticity or reproducible-build proofs.',
                'Only the selected QtCore dependencies were inspected; QtBluetooth and other modules have not been independently versioned.',
                'Equal dependency digests do not establish equal application behavior, source, runtime configuration or device compatibility.',
                'No sample execution, installation, Ghidra/JADX analysis, device access or completion-percentage update.']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--corpus', type=Path, default=Path('/data/analysis/reports/corpus-inventory-v2-20261204.json'))
    p.add_argument('--extraction-root', type=Path, required=True)
    p.add_argument('--evb-extractor', type=Path, default=Path('/data/analysis/tools/evb-static-20261204/extract_evb_static.py'))
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    result = collect(args)
    result['script_sha256'] = sha(Path(__file__).read_bytes())
    with args.output.open('x') as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write('\n')
    print(json.dumps(result['summary']))


if __name__ == '__main__':
    main()
