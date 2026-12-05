#!/usr/bin/env python3
"""Extract a bounded frameRealtime UI contract from five existing Windows exports.
Only static PE bytes and already exported setup/translation bodies are read.
No provider or target is run. Unsupported value flow stays unknown.
"""
import argparse, hashlib, json, re, struct
from pathlib import Path
from collections import Counter
import pefile
from capstone import Cs,CS_ARCH_X86,CS_MODE_32,CS_AC_WRITE
from capstone.x86_const import X86_OP_REG,X86_OP_IMM,X86_OP_MEM

SNAPSHOT_SHA="ee284841692e001dcde8d46a50b367e856f4e941e7dadaf3cb35ba48d456f9de"
ENTRIES={"windows-v1_5-20250511-restored":"0x4d5910","windows-v1_6-20251014-restored":"0x4da290",
 "windows-v1_6-20260806-embedded-original":"0x4daa00","windows-v1_6-20260912-embedded-original":"0x4daa00",
 "windows-v1_7-embedded-original":"0x4dfc50"}
METHODS={"setObjectName","setTitle","setText","setSuffix","setPrefix","setDecimals","setMinimum","setMaximum","setSingleStep","setValue","setReadOnly","setChecked"}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(x,m):
 if not x:raise ValueError(m)
def cpp_name(name):
 m=re.match(r"_ZNK?(\d+)",name)
 if not m:return None,None
 pos=m.end();size=int(m[1]);cls=name[pos:pos+size];pos+=size
 m=re.match(r"(\d+)",name[pos:])
 if not m:return cls,None
 pos+=m.end();size=int(m[1]);return cls,name[pos:pos+size]
def fullreg(name):
 return {"ax":"eax","al":"eax","ah":"eax","cx":"ecx","cl":"ecx","ch":"ecx","dx":"edx","dl":"edx","dh":"edx","bx":"ebx","bl":"ebx","bh":"ebx","si":"esi","di":"edi","bp":"ebp","sp":"esp"}.get(name,name)
def insrow(i):return {"va":hex(i.address),"bytes":i.bytes.hex(),"mnemonic":i.mnemonic,"operands":i.op_str}
def scan(pe,row,phase):
 base=pe.OPTIONAL_HEADER.ImageBase
 imports={i.address:(i.name or b"").decode() for d in pe.DIRECTORY_ENTRY_IMPORT for i in d.imports}
 decoder=Cs(CS_ARCH_X86,CS_MODE_32);decoder.detail=True
 extent=row["body"]["ranges"][0];start,end=int(extent["start"],16),int(extent["end"],16)
 instructions=list(decoder.disasm(pe.get_data(start-base,end-start+1),start))
 require(sum(i.size for i in instructions)==end-start+1,"Main body range does not decode completely")
 all_instructions=[]
 for extent_all in row["body"]["ranges"]:
  aa,bb=int(extent_all["start"],16),int(extent_all["end"],16)
  all_instructions.extend(decoder.disasm(pe.get_data(aa-base,bb-aa+1),aa))
 all_by_address={x.address:x for x in all_instructions}
 successors={};predecessors={x.address:set() for x in all_instructions};all_boundaries={start}
 for instruction in all_instructions:
  following=instruction.address+instruction.size
  edges=[]
  if instruction.mnemonic.startswith("j"):
   require(instruction.operands and instruction.operands[0].type==X86_OP_IMM,"Indirect jump needs a different analysis")
   destination=instruction.operands[0].imm
   require(destination in all_by_address,"Branch leaves the observed function; do not infer a contract")
   edges.append(destination);all_boundaries.add(destination)
   if instruction.mnemonic!="jmp" and following in all_by_address:edges.append(following)
   if following in all_by_address:all_boundaries.add(following)
  elif not instruction.mnemonic.startswith("ret") and following in all_by_address:edges.append(following)
  successors[instruction.address]=edges
  for destination in edges:predecessors[destination].add(instruction.address)
 boundaries={x for x in all_boundaries if start<=x<=end}
 # A cached import may survive a branch only if every native write to its local
 # stores the same literal IAT token, its address is never taken, and a must
 # analysis establishes a prior definition on every observed incoming path.
 temporary={};writes={};address_taken=set()
 for instruction in sorted(all_instructions,key=lambda x:x.address):
  if instruction.address in all_boundaries:temporary={}
  oo=instruction.operands
  for op in oo:
   if op.type==X86_OP_MEM and instruction.reg_name(op.mem.base)=="ebp" and not op.mem.index:
    if instruction.mnemonic=="lea":address_taken.add(op.mem.disp)
    if op.access & CS_AC_WRITE:writes.setdefault(op.mem.disp,[]).append([instruction.address,None])
  assigned=None
  if instruction.mnemonic=="mov" and len(oo)==2 and oo[0].size==oo[1].size==4:
   op=oo[1]
   if op.type==X86_OP_MEM and not op.mem.base and not op.mem.index and op.mem.disp in imports:
    assigned=("import",imports[op.mem.disp],op.mem.disp)
   elif op.type==X86_OP_REG:assigned=temporary.get(fullreg(instruction.reg_name(op.reg)))
   if oo[0].type==X86_OP_MEM and instruction.reg_name(oo[0].mem.base)=="ebp" and not oo[0].mem.index:
    writes[oo[0].mem.disp][-1][1]=assigned
  _,written=instruction.regs_access()
  for register in written:temporary.pop(fullreg(instruction.reg_name(register)),None)
  if instruction.mnemonic=="call":
   for name in ("eax","ecx","edx"):temporary.pop(name,None)
  elif instruction.mnemonic=="mov" and oo and oo[0].type==X86_OP_REG:
   temporary[fullreg(instruction.reg_name(oo[0].reg))]=assigned
 immutable_imports={}
 for offset,rows_ in writes.items():
  values=[value for _,value in rows_]
  if offset not in address_taken and values and values[0] is not None and all(x==values[0] for x in values):
   immutable_imports[offset]=values[0]
 positions={offset:n for n,offset in enumerate(sorted(immutable_imports))}
 definitions={}
 for offset in immutable_imports:
  for address,_ in writes[offset]:definitions[address]=definitions.get(address,0)|(1<<positions[offset])
 reachable=set();todo=[start]
 while todo:
  address=todo.pop()
  if address in reachable:continue
  reachable.add(address);todo.extend(successors[address])
 full=(1<<len(positions))-1
 incoming={address:(0 if address==start else full) for address in reachable}
 outgoing={address:incoming[address]|definitions.get(address,0) for address in reachable}
 changed=True;iterations=0
 while changed:
  changed=False;iterations+=1
  require(iterations<=len(reachable)+1,"Definite-assignment analysis did not converge")
  for address in sorted(reachable):
   if address==start:value_mask=0
   else:
    pred=[outgoing[p] for p in predecessors[address] if p in reachable]
    value_mask=full
    for v in pred:value_mask&=v
    if not pred:value_mask=0
   next_mask=value_mask|definitions.get(address,0)
   if incoming[address]!=value_mask or outgoing[address]!=next_mask:
    incoming[address]=value_mask;outgoing[address]=next_mask;changed=True
 import_proofs=[{"local_offset":offset,"iat":hex(immutable_imports[offset][2]),"import_name":immutable_imports[offset][1],
    "all_write_addresses":[hex(address) for address,_ in writes[offset]],"address_taken":False} for offset in sorted(immutable_imports)]
 first_branch=min((i.address for i in instructions if i.mnemonic.startswith("j")),default=end+1)
 anchors={};anchor_evidence=[]
 for instruction in instructions[:12]:
  oo=instruction.operands;candidate=None
  if instruction.address>=first_branch or not oo or oo[0].type!=X86_OP_REG:continue
  name=instruction.reg_name(oo[0].reg)
  if instruction.mnemonic=="mov" and len(oo)==2 and oo[1].type==X86_OP_REG and instruction.reg_name(oo[1].reg)=="ecx":candidate=("ui",)
  if instruction.mnemonic=="lea" and len(oo)==2 and oo[1].type==X86_OP_MEM and instruction.reg_name(oo[1].mem.base)=="ebp" and not oo[1].mem.index:candidate=("local",oo[1].mem.disp)
  if candidate is None or name not in ("ebx","esi","edi"):continue
  clobbers=[]
  for other in all_instructions:
   _,written=other.regs_access()
   if name in {fullreg(other.reg_name(r)) for r in written} and other.address!=instruction.address:clobbers.append(other.address)
  anchors[name]=candidate;anchor_evidence.append({"register":name,"value":list(candidate),"definition":insrow(instruction),
    "clobber_addresses":[hex(x) for x in clobbers],"survival":"only when must-analysis proves the prologue value on every incoming observed CFG path"})
 require(any(v==("ui",) for v in anchors.values()),"UI base prologue definition missing")
 register_positions={name:n for n,name in enumerate(sorted(anchors))}
 register_defs={};register_kills={}
 for proof in anchor_evidence:
  bit=1<<register_positions[proof["register"]]
  address=int(proof["definition"]["va"],16);register_defs[address]=register_defs.get(address,0)|bit
  for address_text in proof["clobber_addresses"]:
   address=int(address_text,16);register_kills[address]=register_kills.get(address,0)|bit
 register_full=(1<<len(register_positions))-1
 register_in={address:(0 if address==start else register_full) for address in reachable}
 register_out={address:(register_in[address]&~register_kills.get(address,0))|register_defs.get(address,0) for address in reachable}
 changed=True;register_iterations=0
 while changed:
  changed=False;register_iterations+=1
  require(register_iterations<=len(reachable)+1,"Register must-analysis did not converge")
  for address in sorted(reachable):
   mask=0 if address==start else register_full
   if address!=start:
    pred=[register_out[p] for p in predecessors[address] if p in reachable]
    for v in pred:mask&=v
    if not pred:mask=0
   next_mask=(mask&~register_kills.get(address,0))|register_defs.get(address,0)
   if register_in[address]!=mask or register_out[address]!=next_mask:
    register_in[address]=mask;register_out[address]=next_mask;changed=True
 regs={"ecx":("ui",)};locals_={};args={};strings={};alloc_to_slot={};constructors={};field_defs={}
 events=[];unresolved=[];unresolved_targets=[];stackfloat=[];history=[]
 def regname(i,r):
  return fullreg(i.reg_name(r))
 def set_arg(offset,v,size):
  for previous in list(args):
   old=args[previous];old_size=8 if old and old[0]=="double" else 4
   if previous<offset+size and offset<previous+old_size:args.pop(previous,None)
  args[offset]=v
 def memkey(i,op):
  m=op.mem
  if m.index:return None
  b=i.reg_name(m.base)
  if b=="ebp":return ("local",m.disp)
  if b=="esp":return ("arg",m.disp)
  if not m.base:return ("absolute",m.disp)
  if regs.get(b)==("ui",) and m.disp%4==0:return ("slot",m.disp//4)
  return None
 def value(i,op):
  if op.type==X86_OP_IMM:return ("int",op.imm&0xffffffff)
  if op.type==X86_OP_REG:return regs.get(regname(i,op.reg))
  if op.type==X86_OP_MEM:
   k=memkey(i,op)
   if not k:return None
   if k[0]=="local":return locals_.get(k[1])
   if k[0]=="arg":return args.get(k[1])
   if k[0]=="slot":return k
   if k[1] in imports:return ("import",imports[k[1]],k[1])
  return None
 def text_at(v,length=None):
  if not v or v[0]!="int":return None
  try:
   raw=pe.get_data(v[1]-base,(length if length is not None else 1024))
   if length is None:raw=raw.split(b"\0",1)[0]
   require(length is None or len(raw)==length,"Short string read")
   return {"va":hex(v[1]),"utf8":raw.decode("utf-8"),"bytes_hex":raw.hex(),"explicit_length":length}
  except (ValueError,UnicodeDecodeError,pefile.PEFormatError):return None
 for i in instructions:
  if i.address in boundaries and i.address!=start:
   regs={name:value for name,value in anchors.items() if register_in.get(i.address,0)&(1<<register_positions[name])};locals_.clear()
   for offset,token in immutable_imports.items():
    if incoming.get(i.address,0)&(1<<positions[offset]):locals_[offset]=token
   args.clear();strings.clear();alloc_to_slot.clear();constructors.clear();stackfloat.clear();history=[]
  history.append(i);ops=i.operands;m=i.mnemonic
  if m=="mov" and len(ops)==2:
   v=value(i,ops[1]) if ops[0].size==4 else None
   if ops[0].type==X86_OP_REG:
    regs[regname(i,ops[0].reg)]=v if ops[0].size==4 else None
   elif ops[0].type==X86_OP_MEM:
    k=memkey(i,ops[0])
    if k and k[0]=="local":
     locals_[k[1]]=v;strings.pop(k,None)
    elif k and k[0]=="arg":set_arg(k[1],v,ops[0].size)
    elif k and k[0]=="slot":
     field_defs[k[1]]=insrow(i)
     if v and v[0]=="return":alloc_to_slot[v]=k[1]
   continue
  if m=="lea" and len(ops)==2 and ops[0].type==X86_OP_REG:
   regs[regname(i,ops[0].reg)]=memkey(i,ops[1]) if ops[1].type==X86_OP_MEM else None
   continue
  if m=="xor" and len(ops)==2 and ops[0].type==ops[1].type==X86_OP_REG and ops[0].reg==ops[1].reg:
   regs[regname(i,ops[0].reg)]=("int",0);continue
  if m in ("fldz","fld1"):
   stackfloat.append(("float",0.0 if m=="fldz" else 1.0,{"instruction":insrow(i)}));continue
  if m=="fld" and len(ops)==1:
   op=ops[0];k=memkey(i,op) if op.type==X86_OP_MEM else None;v=None
   if k and k[0]=="absolute" and op.size in (4,8):
    raw=pe.get_data(k[1]-base,op.size)
    if len(raw)==op.size:v=("float",struct.unpack("<f" if op.size==4 else "<d",raw)[0],{"va":hex(k[1]),"bytes_hex":raw.hex(),"load_instruction":insrow(i)})
   stackfloat.append(v);continue
  if m=="fstp" and len(ops)==1:
   v=stackfloat.pop() if stackfloat else None
   k=memkey(i,ops[0]) if ops[0].type==X86_OP_MEM else None
   if k and k[0]=="arg":
    set_arg(k[1],("double",v[1],dict(v[2],stack_store_instruction=insrow(i),stored_bytes=8)) if v and v[0]=="float" and ops[0].size==8 else None,ops[0].size)
   elif k and k[0]=="local":locals_.pop(k[1],None);strings.pop(k,None)
   continue
  if m=="call":
   target=value(i,ops[0]);call_name=None;iat=None
   if target and target[0]=="import":call_name=target[1];iat=target[2]
   elif target and target[0]=="int":
    try:
     thunk=list(decoder.disasm(pe.get_data(target[1]-base,6),target[1]))
     if thunk and thunk[0].mnemonic=="jmp":
      tv=value(thunk[0],thunk[0].operands[0])
      if tv and tv[0]=="import":call_name=tv[1];iat=tv[2]
    except (ValueError,pefile.PEFormatError):pass
   if call_name is None and (target is None or target[0]!="int"):
    unresolved_targets.append({"phase":phase,"call":insrow(i),"reason":"callee not established inside the current branch-delimited window"})
   receiver=regs.get("ecx");slot=receiver[1] if receiver and receiver[0]=="slot" else alloc_to_slot.get(receiver)
   cls,method=cpp_name(call_name or "")
   produced=None
   if call_name and "fromUtf8_helper" in call_name:
    length=args.get(8);length=length[1] if length and length[0]=="int" and length[1]<4096 else None
    t=text_at(args.get(4),length)
    if t and args.get(0) and args[0][0]=="local":produced=(args[0],{"kind":"utf8","source":t,"producer":insrow(i),"producer_import":call_name})
   elif call_name and cls=="QCoreApplication" and method=="translate":
    context=text_at(args.get(4));t=text_at(args.get(8))
    if context and t and args.get(0) and args[0][0]=="local":
     produced=(args[0],{"kind":"translation-source","context":context,"source":t,"producer":insrow(i),"producer_import":call_name})
   if call_name and re.search(r"C[12]E",call_name) and receiver and receiver[0]=="return":
    constructors[receiver]={"class":cls,"call":insrow(i),"import":call_name}
   if method in METHODS:
    v=args.get(0);literal=strings.get(v) if v and v[0]=="local" else None
    numeric=None
    if v and call_name.endswith("Ed") and v[0]=="double":numeric=v[1]
    elif v and call_name.endswith("Ei") and v[0]=="int":
     numeric=v[1] if v[1]<0x80000000 else v[1]-0x100000000
    elif v and call_name.endswith("Eb") and v[0]=="int" and v[1] in (0,1):numeric=v[1]
    wanted_string=method in ("setObjectName","setTitle","setText","setSuffix","setPrefix")
    resolved=slot is not None and (literal is not None if wanted_string else numeric is not None)
    if resolved:
     event={"phase":phase,"slot_index":slot,"member_offset":hex(slot*4),"class":cls,"method":method,
      "value":literal["source"]["utf8"] if wanted_string else numeric,
      "call":insrow(i),"import_name":call_name,"iat":hex(iat),"window":list(map(insrow,history[-5:])),
      "receiver_basis":"UI-member load or allocation token stored in that member",
      "field_store":field_defs.get(slot)}
     if literal:event["string_evidence"]=literal
     if v and v[0]=="double":event["numeric_evidence"]=v[2]
     if method=="setObjectName" and receiver in constructors:event["constructor"]=constructors[receiver]
     events.append(event)
    else:unresolved.append({"phase":phase,"call_va":hex(i.address),"import_name":call_name,"method":method,
      "receiver_slot":slot,"reason":"receiver or explicit argument not established by supported static flow"})
   strings.clear()
   if produced:strings[produced[0]]=produced[1]
   args.clear()
   regs["eax"]=("return",i.address);regs["ecx"]=None;regs["edx"]=None
   continue
  # Calls preserve only callee-saved registers in this model. Unsupported writes
  # lose information; no missing value is guessed from adjacent string presence.
  if m.startswith("f"):
   stackfloat.clear()
  for op in ops:
   if op.type==X86_OP_MEM and op.access & CS_AC_WRITE:
    k=memkey(i,op)
    if k and k[0]=="local":
     locals_[k[1]]=None;strings.pop(k,None)
    elif k and k[0]=="arg":set_arg(k[1],None,op.size)
  try:
   _,written=i.regs_access()
   for register in written:
    n=regname(i,register)
    if n not in ("esp","ebp","eflags","fpsw"):regs[n]=None
  except Exception:pass
 return {"entry":row["address"],"primary_body_range":extent,"decoded_instructions":len(instructions),
         "events":events,"unresolved_selected_calls":unresolved,"unresolved_call_targets":unresolved_targets,
         "branch_barriers":sorted(hex(x) for x in boundaries),"invariant_register_evidence":anchor_evidence,
         "immutable_import_locals":import_proofs,"cfg_reachable_instructions":len(reachable),"definite_assignment_iterations":iterations,"register_must_iterations":register_iterations,
         "additional_ranges_not_interpreted":row["body"]["ranges"][1:]}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--snapshot",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 require(sha(a.snapshot)==SNAPSHOT_SHA,"Unexpected snapshot");require(not a.output.exists(),"Use new output")
 s=json.loads(a.snapshot.read_bytes());images=[]
 for image in s["images"]:
  if image["id"] not in ENTRIES:continue
  require(sha(image["target_path"])==image["target_sha256"] and sha(image["index_path"])==image["index_sha256"],"Source identity changed")
  index=json.loads(Path(image["index_path"]).read_bytes());rows={r["address"]:r for r in index["functions"]}
  entry=ENTRIES[image["id"]];row=rows[entry];path=Path(image["index_path"]).parent/row["relative_path"]
  require(sha(path)==row["sha256"],"Setup body changed");pseudocode=path.read_text()
  # One explicit setup caller relationship selects the already exported callee.
  match=re.search(r"(FUN_([0-9a-f]{8}))\(param_1\);\s*QMetaObject::connectSlotsByName",pseudocode)
  require(match,"Bounded translation callee pattern missing");translate="0x"+match[2].lstrip("0");tr=rows[translate]
  tp=Path(image["index_path"]).parent/tr["relative_path"];require(tr["status"]=="written" and sha(tp)==tr["sha256"],"Translation export changed")
  pe=pefile.PE(image["target_path"]);setup=scan(pe,row,"setup");translation=scan(pe,tr,"translation")
  # Confirm that the inferred translation callee is directly called in setup.
  decoder=Cs(CS_ARCH_X86,CS_MODE_32)
  rr=row["body"]["ranges"][0];lo,hi=int(rr["start"],16),int(rr["end"],16);base=pe.OPTIONAL_HEADER.ImageBase
  calls=[insrow(i) for i in decoder.disasm(pe.get_data(lo-base,hi-lo+1),lo) if i.mnemonic=="call" and i.op_str==translate]
  require(len(calls)==1,"Translation caller relation not unique")
  objects={}
  for event in setup["events"]:
   if event["method"]=="setObjectName":
    slot=event["slot_index"];require(slot not in objects,"Duplicate object-name field")
    objects[slot]={"slot_index":slot,"member_offset":hex(slot*4),"object_name":event["value"],
      "constructor_class":event.get("constructor",{}).get("class"),"name_evidence":event,
      "explicit_properties":[],"translated_properties":[],"parent":"not reconstructed","layout":"not reconstructed"}
  for event in setup["events"]:
   if event["method"]!="setObjectName" and event["slot_index"] in objects:objects[event["slot_index"]]["explicit_properties"].append(event)
  for event in translation["events"]:
   if event["slot_index"] in objects:objects[event["slot_index"]]["translated_properties"].append(event)
  normalized=[{"slot_index":x["slot_index"],"object_name":x["object_name"],"constructor_class":x["constructor_class"],
    "properties":[[e["class"],e["method"],e["value"]] for e in x["explicit_properties"]],
    "translated_properties":[[e["class"],e["method"],e["value"]] for e in x["translated_properties"]]} for x in sorted(objects.values(),key=lambda x:x["slot_index"])]
  images.append({"id":image["id"],"target_path":image["target_path"],"target_sha256":image["target_sha256"],"index_path":image["index_path"],"index_sha256":image["index_sha256"],
    "setup":{"path":str(path),"sha256":row["sha256"],"entry":entry},"translation":{"path":str(tp),"sha256":tr["sha256"],"entry":translate,"direct_call":calls[0]},
    "objects":sorted(objects.values(),key=lambda x:x["slot_index"]),"counts":{"named_objects":len(objects),
      "setup_property_calls":sum(len(x["explicit_properties"]) for x in objects.values()),"translated_property_calls":sum(len(x["translated_properties"]) for x in objects.values()),
      "unresolved_selected_calls":len(setup["unresolved_selected_calls"])+len(translation["unresolved_selected_calls"]),
      "unresolved_call_targets":len(setup["unresolved_call_targets"])+len(translation["unresolved_call_targets"])},
    "unresolved_selected_calls":setup["unresolved_selected_calls"]+translation["unresolved_selected_calls"],
    "unresolved_call_targets":setup["unresolved_call_targets"]+translation["unresolved_call_targets"],
    "flow_guards":{"setup":{"branch_barriers":setup["branch_barriers"],"invariant_register_evidence":setup["invariant_register_evidence"],"immutable_import_locals":setup["immutable_import_locals"],"cfg_reachable_instructions":setup["cfg_reachable_instructions"],"definite_assignment_iterations":setup["definite_assignment_iterations"]},
     "translation":{"branch_barriers":translation["branch_barriers"],"invariant_register_evidence":translation["invariant_register_evidence"],"immutable_import_locals":translation["immutable_import_locals"],"cfg_reachable_instructions":translation["cfg_reachable_instructions"],"definite_assignment_iterations":translation["definite_assignment_iterations"]}},
    "normalized_contract":normalized,
    "normalized_contract_sha256":hashlib.sha256(json.dumps(normalized,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
    "additional_ranges_not_interpreted":{"setup":setup["additional_ranges_not_interpreted"],"translation":translation["additional_ranges_not_interpreted"]}})
 require(len(images)==5,"Expected five-image scope")
 reference=next(x for x in images if x["id"]=="windows-v1_7-embedded-original")
 comparison=[]
 for x in images:
  if x is reference:continue
  old={r["slot_index"]:r for r in x["normalized_contract"]};new={r["slot_index"]:r for r in reference["normalized_contract"]}
  equal=[slot for slot in sorted(set(old)&set(new)) if old[slot]==new[slot]]
  differences=[{"slot_index":slot,"image":old.get(slot),"reference":new.get(slot)} for slot in sorted(set(old)|set(new)) if old.get(slot)!=new.get(slot)]
  comparison.append({"image":x["id"],"reference":reference["id"],"exact_matching_recovered_object_contracts":len(equal),"differences":differences,
    "basis":"Exact equality only of the explicitly recovered field/name/class/setter tuples; no whole-UI equivalence"})
 out={"schema_version":1,"snapshot_path":str(a.snapshot),"snapshot_sha256":sha(a.snapshot),"script_sha256":sha(__file__),"scope":"Five Windows setup bodies and their existing directly called translation bodies","native_provider_invocations":0,"target_execution":False,"semantic_percent":None,
  "images":images,"comparison_with_v1_7":comparison,
  "limitations":["This is a deliberately bounded static value tracker, not general symbolic execution.",
    "Only the first contiguous provider body range is interpreted; out-of-line cleanup/name branches remain recorded and outside the map.",
    "Supported moves, local/import function pointers, explicit stack arguments and literal floating loads are tracked; unsupported writes and width extensions lose information.",
    "Every branch and branch destination clears temporaries, locals, argument strings and floating state. Prologue-defined callee-saved UI/buffer registers survive only where must-analysis proves their value before subsequent clobbers; cached IAT locals survive only under unique-write-value, non-escaped-address and must-definite-assignment checks on the full observed direct CFG.",
    "Numeric Ed setters require an explicit eight-byte floating stack store; Ei and Eb use distinct guarded scalar paths.",
    "Retained producer/argument chains stay within branch-delimited windows; runtime reachability and Qt cleanup behavior remain unknown.",
    "Object names require a resolved setObjectName receiver and a producer-linked string argument.",
    "Displayed text records translation source strings; installed translations and runtime locale are unknown.",
    "Numeric setter values are UI configuration, not wire-protocol ranges or physical safety limits.",
    "No parent hierarchy, layout ordering, signal-slot edge, live value binding, complete widget census or hardware behavior is inferred."]}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(out,indent=2,ensure_ascii=False)+"\n")
 print(json.dumps({"output":str(a.output),"sha256":sha(a.output),"images":[{"id":x["id"],**x["counts"],"normalized_contract_sha256":x["normalized_contract_sha256"]} for x in images],"comparison":[{"image":x["image"],"equal":x["exact_matching_recovered_object_contracts"],"differences":len(x["differences"])} for x in comparison]}))
if __name__=="__main__":main()
