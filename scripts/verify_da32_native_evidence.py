"""Independent static review; does not import the author's collector."""
import hashlib
import json
from pathlib import Path
import struct
import capstone


def sha(b):
    return hashlib.sha256(b).hexdigest()


path = Path('/data/analysis/reports/da32-contract-proof-20261205.json')
proof_bytes = path.read_bytes()
assert sha(proof_bytes) == '43674c228b84b67c9db406a705cda6d07daa3c5b4ca84205001c6713352807b0'
p = json.loads(proof_bytes)
blobs = {}
for name, meta in p['inputs'].items():
    b = Path(meta['path']).read_bytes()
    assert len(b) == meta['size_bytes'] and sha(b) == meta['sha256'], name
    blobs[name] = b


def parse_pe(data):
    pe = struct.unpack_from('<I', data, 0x3c)[0]
    assert data[pe:pe+4] == b'PE\0\0'
    count = struct.unpack_from('<H', data, pe+6)[0]
    opt_size = struct.unpack_from('<H', data, pe+20)[0]
    opt = pe+24
    assert struct.unpack_from('<H', data, opt)[0] == 0x10b
    base = struct.unpack_from('<I', data, opt+28)[0]
    sections = []
    for i in range(count):
        off = opt+opt_size+i*40
        name, vsz, va, size, ptr = struct.unpack_from('<8sIIII', data, off)
        sections.append((name.rstrip(b'\0').decode(), va, size, ptr))

    def loc(va, size):
        rva = va-base
        matches = [ptr+rva-start for _, start, span, ptr in sections
                   if start <= rva and rva+size <= start+span]
        assert len(matches) == 1, hex(va)
        return matches[0]

    return base, opt, sections, loc


base, opt, sections, ploc = parse_pe(blobs['windows_pe'])
wbase, wopt, wsections, wloc = parse_pe(blobs['wrapper'])
assert base == wbase == 0x400000
for row in p['identical_windows_sections']:
    sec = next(s for s in sections if s[0] == row['name'])
    old = next(s for s in wsections if s[0] == row['name'])
    b = blobs['windows_pe'][sec[3]:sec[3]+sec[2]]
    assert b == blobs['wrapper'][old[3]:old[3]+old[2]]
    assert sec[1] == old[1] and sha(b) == row['sha256']

elf = blobs['android_elf']
assert elf[:6] == b'\x7fELF\x02\x01'
phoff = struct.unpack_from('<Q', elf, 32)[0]
phsz, phn = struct.unpack_from('<HH', elf, 54)
ph = [struct.unpack_from('<IIQQQQQQ', elf, phoff+i*phsz) for i in range(phn)]


def aloc(va, size):
    va -= 0x100000
    offs = [s[2]+va-s[3] for s in ph if s[0] == 1 and s[3] <= va and va+size <= s[3]+s[5]]
    assert len(offs) == 1, hex(va)
    return offs[0]


locs = {'windows': ploc, 'android': aloc}
data = {'windows': blobs['windows_pe'], 'android': elf}
md = {'windows': capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32),
      'android': capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)}


def instructions(platform, start, end):
    off = locs[platform](start, end-start)
    b = data[platform][off:off+end-start]
    ins = list(md[platform].disasm(b, start))
    assert sum(i.size for i in ins) == len(b)
    return b, off, [{'va':hex(i.address), 'mnemonic':i.mnemonic,'operands':i.op_str} for i in ins]


for row in p['windows']:
    b, off, ins = instructions(row['platform'], int(row['start_va'],16), int(row['end_va_exclusive'],16))
    assert off == int(row['file_offset'],16)
    assert b.hex() == row['bytes_hex'] and sha(b) == row['sha256']
    assert ins == row['instructions'], row['id']

indexes = {}
for plat in ('windows','android'):
    idx = json.loads(blobs[plat+'_index'])
    assert idx['analysis_profile_digest'] == p['analysis_profiles'][plat]
    assert idx['target_sha256'] == p['inputs']['windows_pe' if plat == 'windows' else 'android_elf']['sha256']
    indexes[plat] = {r['address']:r for r in idx['functions']}
for row in p['verified_exports']:
    idx = indexes[row['platform']][row['address']]
    assert idx['status'] == 'written' and idx['sha256'] == row['sha256']
    root = Path(p['inputs'][row['platform']+'_index']['path']).parent
    b = (root/row['relative_path']).read_bytes()
    assert len(b) == row['size_bytes'] and sha(b) == row['sha256']

# Resolve the PE import table directly, without pefile or collector code.
pe_data = blobs['windows_pe']
import_rva = struct.unpack_from('<I', pe_data, opt+104)[0]
imports = {}
d = ploc(base+import_rva,20)
while pe_data[d:d+20] != bytes(20):
    original, _, _, dll_rva, first = struct.unpack_from('<5I', pe_data,d)
    n = ploc(base+dll_rva,1)
    dll = pe_data[n:pe_data.index(b'\0',n)].decode()
    lookup = ploc(base+(original or first),4)
    i=0
    while True:
        target=struct.unpack_from('<I',pe_data,lookup+i*4)[0]
        if not target:
            break
        if not target & 0x80000000:
            n=ploc(base+target,3)+2
            imports[base+first+i*4]=(dll,pe_data[n:pe_data.index(b'\0',n)].decode())
        i+=1
    d+=20
assert imports[0xf59f88] == ('msvcrt.dll','frexp')

# Parse ELF symbol tables and RELA bindings directly.
shoff=struct.unpack_from('<Q',elf,40)[0]
shsz,shn=struct.unpack_from('<HH',elf,58)
sh=[struct.unpack_from('<IIQQQQIIQQ',elf,shoff+i*shsz) for i in range(shn)]
symbols={}
for j,s in enumerate(sh):
    if s[1] not in (2,11): continue
    st=sh[s[6]]
    names=elf[st[4]:st[4]+st[5]]
    rows=[]
    for off in range(s[4],s[4]+s[5],s[9]):
        no,_,_,_,va,size=struct.unpack_from('<IBBHQQ',elf,off)
        name=names[no:names.index(b'\0',no)].decode()
        rows.append((name,va,size))
    symbols[j]=rows
relocations={}
for s in sh:
    if s[1]!=4: continue
    for off in range(s[4],s[4]+s[5],s[9]):
        target,info,addend=struct.unpack_from('<QQq',elf,off)
        relocations[target]=symbols[s[6]][info>>32]

resolved=[]
for va,expected,definition in [
    (0x1f3390,'frexpf',None),(0x1f6310,'ldexpf',None),
    (0x1ee170,'_ZN12ValueByteArr18valueDecomposeDA32Ed',0x24df5c),
    (0x1f8ad0,'_ZN12ValueByteArr16valueComposeDA32Ev',0x24e4e8)]:
    off=aloc(va,16)
    adrp,ldr,add,br=struct.unpack_from('<4I',elf,off)
    imm=(((adrp>>5)&0x7ffff)<<2)|((adrp>>29)&3)
    if imm & (1<<20): imm-=1<<21
    got=((va-0x100000)&~0xfff)+(imm<<12)+(((ldr>>10)&0xfff)*8)
    name,entry,size=relocations[got]
    assert name==expected and (definition is None or entry==definition)
    resolved.append({'plt_ghidra_va':hex(va),'got_elf_va':hex(got),'symbol':name,'symbol_elf_va':hex(entry)})

for row in p['constants']:
    off=ploc(int(row['va'],16),4)
    b=pe_data[off:off+4]
    assert b.hex()==row['bytes_hex'] and struct.unpack('<f',b)[0]==row['value']

extra=[]
for plat,va in [('windows',0x49d080),('windows',0x49d4b0),('windows',0x4a0790),('windows',0x4a0b70),
                ('android',0x34dda0),('android',0x34e38c),('android',0x34e4e8)]:
    r=indexes[plat][hex(va)]
    end=int(r['body']['ranges'][-1]['end'],16)+1
    b,off,ins=instructions(plat,va,end)
    root=Path(p['inputs'][plat+'_index']['path']).parent
    source=(root/r['relative_path']).read_bytes()
    assert sha(source)==r['sha256']
    extra.append({'platform':plat,'start_va':hex(va),'end_va_exclusive':hex(end),'sha256':sha(b),
                  'export_sha256':sha(source),'instructions':ins})

print(json.dumps({'status':'all_checks_passed','proof_sha256':sha(proof_bytes),
                  'input_files_verified':len(blobs),'windows_verified':len(p['windows']),
                  'exports_verified':len(p['verified_exports']),'windows_sections_verified':3,
                  'windows_frexp':imports[0xf59f88],'android_bindings':resolved,
                  'additional_instruction_ranges':extra},sort_keys=True))
