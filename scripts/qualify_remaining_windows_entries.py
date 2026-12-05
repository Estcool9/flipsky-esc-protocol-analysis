#!/usr/bin/env python3
"""Qualify the four remaining Windows GUI entries using static PE bytes.
No target or native-analysis provider is executed. Failure aborts eligibility.
"""
from pathlib import Path
import argparse, hashlib, json, struct
from datetime import datetime, timezone
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

EXPECTED = {
 "windows-v1_5-20250511-restored": "0x4d5910",
 "windows-v1_6-20251014-restored": "0x4da290",
 "windows-v1_6-20260806-embedded-original": "0x4daa00",
 "windows-v1_6-20260912-embedded-original": "0x4daa00",
}
BASELINE_SHA = "eb8de070639ee0f7d9b9907f807b53605643edec558db5a73d9174420e63c774"
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def require(value, message):
 if not value: raise ValueError(message)
def records(decoded):
 return [{"va":hex(i.address),"bytes":i.bytes.hex(),"mnemonic":i.mnemonic,"operands":i.op_str} for i in decoded]
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--snapshot",type=Path,required=True)
 ap.add_argument("--output",type=Path,required=True)
 a=ap.parse_args()
 require(sha(a.snapshot)==BASELINE_SHA,"Unexpected baseline snapshot")
 require(not a.output.exists(),"Use a fresh eligibility output")
 s=json.loads(a.snapshot.read_bytes()); selected=[]
 for im in s["images"]:
  if im["id"] not in EXPECTED: continue
  require(sha(im["target_path"])==im["target_sha256"],"Target changed")
  require(sha(im["index_path"])==im["index_sha256"],"Index changed")
  index=json.loads(Path(im["index_path"]).read_bytes())
  failures=[x for x in index["functions"] if x["status"]=="failed"]
  require(len(failures)==1 and failures[0]["address"]==EXPECTED[im["id"]],"Unexpected failed set")
  f=failures[0]; require(f["failure"]["code"]=="deadline","Not a deadline")
  require(index["target_sha256"]==im["target_sha256"] and index["analysis_profile_digest"]==im["analysis_profile_digest"],"Index identity mismatch")
  p=pefile.PE(im["target_path"]); base=p.OPTIONAL_HEADER.ImageBase
  require(base==0x400000 and p.FILE_HEADER.Machine==0x14c,"Expected x86 PE")
  require(p.FILE_HEADER.NumberOfSymbols==0,"COFF symbol state changed")
  text=next(x for x in p.sections if x.Name.rstrip(b"\0")==b".text")
  entry=int(f["address"],16)
  require(base+text.VirtualAddress<=entry<base+text.VirtualAddress+text.Misc_VirtualSize and text.Characteristics&0x20000000,"Entry is not executable text")
  read=lambda va,n:p.get_data(va-base,n)
  decoder=Cs(CS_ARCH_X86,CS_MODE_32)
  prologue=list(decoder.disasm(read(entry,128),entry))
  require([(x.mnemonic,x.op_str) for x in prologue[:8]]==[
   ("push","ebp"),("mov","ebp, esp"),("push","edi"),("push","esi"),("push","ebx"),
   ("lea","esi, [ebp - 0x20]"),("mov","ebx, ecx"),("sub","esp, 0xfc")],"Unexpected prologue")
  imports={}
  for desc in p.DIRECTORY_ENTRY_IMPORT:
   for item in desc.imports:
    if item.name: imports[item.name.decode()]={"iat":hex(item.address),"name":item.name.decode(),"dll":desc.dll.decode()}
  names=["_ZNK7QObject10objectNameEv","_ZN7QObject13setObjectNameERK7QString","_ZN7QString15fromUtf8_helperEPKci","_ZN7QWidget6resizeERK5QSize"]
  qt={name:imports[name] for name in names}
  require(prologue[11].mnemonic=="call" and prologue[11].op_str=="dword ptr ["+qt[names[0]]["iat"]+"]","QObject objectName call not established")
  je=prologue[18]; require(je.mnemonic=="je","Expected empty-name conditional")
  branch_va=int(je.op_str,16)
  branch=list(decoder.disasm(read(branch_va,56),branch_va))
  require(len(branch)==13,"Naming branch decoding changed")
  require(branch[0].op_str=="eax, dword ptr ["+qt[names[2]]["iat"]+"]","UTF8 import not loaded")
  require(branch[1].op_str=="dword ptr [esp + 8], 0xd","Length13 not established")
  require(branch[2].mnemonic=="mov" and branch[2].op_str.startswith("dword ptr [esp + 4], "),"Missing name argument")
  string_va=int(branch[2].op_str.rsplit(", ",1)[1],16)
  require(read(string_va,14)==b"frameRealtime\0","Different widget name")
  require(branch[5].mnemonic=="call" and branch[5].op_str=="eax","UTF8 call not established")
  require(branch[8].mnemonic=="call" and branch[8].op_str=="dword ptr ["+qt[names[1]]["iat"]+"]","setObjectName call not established")
  require(branch[-1].mnemonic=="jmp" and entry<=int(branch[-1].op_str,16)<entry+128,"Naming branch does not return to prologue")
  raw=text.get_data(); start=base+text.VirtualAddress; callers=[]
  for n in range(len(raw)-4):
   if raw[n]!=0xe8 or start+n+5+struct.unpack_from("<i",raw,n+1)[0]!=entry: continue
   va=start+n; owners=[]
   for row in index["functions"]:
    for extent in row.get("body",{}).get("ranges",[]):
     lo,hi=int(extent["start"],16),int(extent["end"],16)
     if not lo<=va<=hi: continue
     decoded=list(decoder.disasm(read(lo,hi-lo+1),lo))
     matches=[j for j,x in enumerate(decoded) if x.address==va and x.mnemonic=="call" and x.op_str==hex(entry)]
     if not matches: continue
     require(row["status"]=="written","Caller body missing")
     path=(Path(im["index_path"]).parent/row["relative_path"]).resolve()
     require(path.is_relative_to(Path(im["index_path"]).parent.resolve()),"Unsafe caller path")
     require(sha(path)==row["sha256"],"Caller body changed")
     j=matches[0]
     owners.append({"address":row["address"],"provider_name":row["name"],"body_range":extent,
       "relative_path":row["relative_path"],"export_sha256":row["sha256"],
       "decoded_instruction_count_from_range_start":j+1,
       "window":records(decoded[max(0,j-6):j+7])})
   if owners:callers.append({"va":hex(va),"owners":owners})
  require(callers,"No independently decoded direct caller")
  source=im["container_links"][0]
  require(sha(source["source_path"])==source["source_sha256"],"Distribution source changed")
  wrapper=pefile.PE(source["source_path"]);sections=[]
  for name in (b".text",b".rdata",b".idata"):
   sec=next(x for x in p.sections if x.Name.rstrip(b"\0")==name)
   original=wrapper.get_data(sec.VirtualAddress,sec.SizeOfRawData)
   actual=sec.get_data()
   require(len(original)==len(actual) and original==actual,"Source section differs: "+name.decode())
   sections.append({"name":name.decode(),"rva":hex(sec.VirtualAddress),"bytes":len(actual),
                    "sha256":hashlib.sha256(actual).hexdigest(),"matches_distributed_source":True})
  proof={"address":f["address"],"provider_name":f["name"],
    "kind":"x86-executable-section-prologue-decoded-direct-caller-and-Qt-name-arguments",
    "semantic_attribution":"GUI initialization for widget named frameRealtime; inferred from instructions, not a native function symbol",
    "coff_symbol_count":0,"entry_instructions":records(prologue),"naming_branch":records(branch),
    "widget_name":{"va":hex(string_va),"ascii":"frameRealtime","explicit_length":13},
    "qt_imports":list(qt.values()),"direct_callers":callers,"provider_body_ranges":f["body"]["ranges"],
    "source_path":source["source_path"],"source_sha256":source["source_sha256"],
    "source_relationship":source["relationship"],"preserved_source_sections":sections,
    "full_function_semantics":"unknown"}
  selected.append({"id":im["id"],"target_path":im["target_path"],"target_sha256":im["target_sha256"],
    "index_path":im["index_path"],"index_sha256":im["index_sha256"],"analysis_profile_digest":im["analysis_profile_digest"],
    "eligible":True,"failed_addresses":[f["address"]],"code_evidence":[proof]})
 require(len(selected)==4,"Incomplete selection")
 out={"schema_version":1,"scope":"One bounded180second wave for four previously unselected Windows entries",
   "created_at_utc":datetime.now(timezone.utc).isoformat(),"script_sha256":sha(__file__),
   "snapshot_path":str(a.snapshot),"snapshot_sha256":sha(a.snapshot),
   "snapshot_observed_at_utc":s["consolidated_at_utc"],"maximum_images":4,"function_seconds":180,
   "target_seconds":600,"global_seconds":900,"max_workers":2,"targets":selected,
   "target_execution":False,"provider_invocations_during_qualification":0,
   "limitations":["Eligibility establishes corroborated code entries, not semantic correctness.",
    "Provider body ranges and inventory remain provider observations.",
    "GUI attribution uses native bytes and Qt imports; the images contain no COFF function names.",
    "Two images are metadata-restored analysis derivatives; two are exact VFS images."]}
 a.output.write_text(json.dumps(out,indent=2)+"\n")
 print(json.dumps({"path":str(a.output),"sha256":sha(a.output),"eligible_targets":len(selected),
 "decoded_callers":sum(len(x["code_evidence"][0]["direct_callers"]) for x in selected),
 "preserved_source_sections":sum(len(x["code_evidence"][0]["preserved_source_sections"]) for x in selected)}))
if __name__=="__main__":main()
