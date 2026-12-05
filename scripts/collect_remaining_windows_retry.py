#!/usr/bin/env python3
"""Consolidate one closed four-Windows-entry retry wave without losing provenance.
Static evidence reads only; no target or native-analysis provider is executed.
Existing exports/snapshots remain immutable. The existing diagnostic scanner is
reused byte-for-byte, with an explicit prior cache and preservation receipts.
"""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import argparse, copy, gzip, hashlib, json, subprocess, sys

BASELINE_SHA="eb8de070639ee0f7d9b9907f807b53605643edec558db5a73d9174420e63c774"
UNIVERSE_SHA="7624ad413446a8d0fb8783e27d9941bb6668eb9a0fc472954eea00e14d6c6040"
PRIOR_AUDIT_SHA="65b044be3aacda1d53d38f8ae206cbca0d4f9cf7d6f944e5847a6beaa43e59cc"
EXPECTED={"windows-v1_5-20250511-restored","windows-v1_6-20251014-restored",
 "windows-v1_6-20260806-embedded-original","windows-v1_6-20260912-embedded-original"}
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_bytes())
def require(x,message):
 if not x:raise ValueError(message)
def write(path,value):
 with Path(path).open("x") as f:f.write(json.dumps(value,indent=2,ensure_ascii=False)+"\n")
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for flag in ["snapshot","universe","campaign","output-dir","prior-audit","prior-cache","support-dir"]:
  ap.add_argument("--"+flag,type=Path,required=True)
 ap.add_argument("--stamp",required=True)
 ap.add_argument("--prior-campaign",type=Path,action="append",default=[])
 a=ap.parse_args();sys.path.insert(0,str(a.support_dir))
 from run_rea_final_code_retry_reviewed import classify_export_result, existing_rea_cli
 from consolidate_corpus_snapshot_final_retry import from_measurement
 from summarize_decompile_corpus import summarize
 from summarize_application_coverage import build
 from audit_pseudocode_warnings import audit
 from compare_pseudocode_warning_audits import compare
 require(not existing_rea_cli(),"Native jobs still active")
 require(sha(a.snapshot)==BASELINE_SHA and sha(a.universe)==UNIVERSE_SHA,"Unexpected baseline/universe")
 require(not a.output_dir.exists(),"Use a fresh output directory")
 require(sha(a.prior_audit)==PRIOR_AUDIT_SHA,"Prior audit differs from the published T1442 audit")
 baseline=read(a.snapshot);universe=read(a.universe);old_audit=read(a.prior_audit)
 require(old_audit["snapshot_sha256"]==BASELINE_SHA and old_audit["universe_sha256"]==UNIVERSE_SHA,"Prior audit scope differs")
 require(sha(a.prior_cache)==old_audit["cache"]["sha256"],"Prior diagnostic cache changed")
 summary=read(a.campaign/"campaign-summary.json")
 require(summary["state"]=="queue_accounted_for" and summary.get("finished_at_utc"),"Campaign is not closed")
 require({x["id"] for x in summary["jobs"]}==EXPECTED and len(summary["jobs"])==4,"Unexpected campaign target set")
 require({x["id"] for x in summary["results"]}==EXPECTED and len(summary["results"])==4,"Campaign result set differs")
 require(summary["max_workers"]<=2 and summary["wall_budget_seconds"]<=900,"Campaign bounds changed")
 images={x["id"]:copy.deepcopy(x) for x in baseline["images"]}
 old_by_id={x["id"]:x for x in baseline["images"]}
 reviewed={x["id"]:x for x in baseline["reviewed_job_receipts"]}
 transitions=[];accepted=[]
 for recorded in summary["results"]:
  rp=a.campaign/(recorded["id"]+".receipt.json");r=read(rp)
  require(r==recorded,"Campaign receipt mismatch")
  require(r["function_timeout_seconds"]==180 and r["wall_timeout_seconds"]<=600,"Per-job bounds changed")
  evidence=read(r["stdout_path"]) if Path(r["stdout_path"]).stat().st_size else None
  mp=Path(r["measurement_path"]);m=read(mp)
  require(sha(mp)==r["measurement_sha256"],"Measurement changed")
  state,issues=classify_export_result(r,evidence,m)
  require(state==r["state"],"Receipt classification changed")
  reviewed[r["id"]]={"id":r["id"],"receipt_path":str(rp),"receipt_sha256":sha(rp),
    "recorded_state":r["state"],"reviewed_state":state,"review_issues":issues,
    "evidence_id":r.get("evidence_id"),"run_counts":r.get("counts"),
    "exit_code":r.get("exit_code"),"elapsed_seconds":r.get("elapsed_seconds")}
  if state not in ("completed","completed_with_function_failures","partial_export"):continue
  old=old_by_id[r["id"]];image=from_measurement(r,mp);preservation=r["preservation"]
  require(image["target_sha256"]==old["target_sha256"] and image["analysis_profile_digest"]==old["analysis_profile_digest"],"Image/profile changed")
  require(preservation["source_index_sha256"]==old["index_sha256"],"Preservation chain does not start at baseline")
  require(preservation["previous_written_files"]==old["verified_written_files"],"Previous body count differs")
  require(image["index_rows"]==old["index_rows"] and image["status_counts"].get("external",0)==old["status_counts"].get("external",0),"Denominator changed")
  # Preserve original container/derivation links, and rehash every referenced file.
  image["container_links"]=copy.deepcopy(old["container_links"])
  for link in image["container_links"]:
   if "source_path" in link:require(sha(link["source_path"])==link["source_sha256"],"Container changed")
   if "manifest_path" in link:require(sha(link["manifest_path"])==link["manifest_sha256"],"Derivation manifest changed")
  image["prior_export_preservation"]=preservation
  image["retry_eligibility_validation"]=r["eligibility_validation"]
  images[r["id"]]=image;accepted.append(r["id"])
  if image["index_sha256"]!=old["index_sha256"]:
   transitions.append({"id":r["id"],"from_index_sha256":old["index_sha256"],
    "to_index_sha256":image["index_sha256"],"preserved_written_files":preservation["previous_written_files_preserved"],
    "resolved_failure_addresses":preservation["resolved_failure_addresses"],
    "receipt_sha256":sha(rp)})
 totals=Counter()
 for identifier,image in images.items():
  require(sha(image["index_path"])==image["index_sha256"] and sha(image["target_path"])==image["target_sha256"],"Canonical bytes changed")
  index=read(image["index_path"]);counts=dict(Counter(x["status"] for x in index["functions"]))
  require(counts==image["status_counts"] and len(index["functions"])==image["index_rows"],"Canonical counts changed")
  require(image["verified_written_files"]==counts.get("written",0),"Written count mismatch")
  require(index["target_sha256"]==image["target_sha256"] and index["analysis_profile_digest"]==image["analysis_profile_digest"],"Canonical identity changed")
  require(not image["issues"],"Image integrity issue")
  totals.update(counts)
 out=copy.deepcopy(baseline)
 out.update(consolidated_at_utc=datetime.now(timezone.utc).isoformat(),script_sha256=sha(__file__),
   baseline_path=str(a.snapshot),baseline_sha256=sha(a.snapshot),campaign_sources=[str(a.campaign)],
   images=sorted(images.values(),key=lambda x:x["id"]),reviewed_job_receipts=sorted(reviewed.values(),key=lambda x:x["id"]),
   pending_job_receipts=[x for x in baseline.get("pending_job_receipts",[]) if x["id"] not in EXPECTED],
   skipped_job_receipts=baseline.get("skipped_job_receipts",[]),
   totals_across_images={"image_exports":len(images),"distinct_target_sha256":len({x["target_sha256"] for x in images.values()}),
    "status_counts":dict(totals),"verified_written_files":totals["written"],"images_with_integrity_issues":0})
 a.output_dir.mkdir(parents=True,exist_ok=False)
 snapshot_path=a.output_dir/("decompilation-corpus-manifest-"+a.stamp+".json");write(snapshot_path,out)
 application=build(universe,out);application.update(snapshot_sha256=sha(snapshot_path),universe_sha256=sha(a.universe))
 write(a.output_dir/("application-progress-"+a.stamp+".json"),application)
 overall=summarize(out);overall["source_manifest_sha256"]=sha(snapshot_path)
 require(not overall["issues"],"Summary issues")
 write(a.output_dir/("decompilation-progress-"+a.stamp+".json"),overall)
 chain={"snapshot_chain_sha256":[sha(a.snapshot),sha(snapshot_path)],"validated_transition_count":len(transitions),
  "transitions":transitions,"basis":"Recorded independent preservation checks for accepted cloned exports; unchanged indexes reuse earlier body observations. This chain does not claim cached bodies were freshly reread."}
 chain_path=a.output_dir/("pseudocode-warning-preservation-chain-"+a.stamp+".json");write(chain_path,chain)
 audited=audit(snapshot_path,a.universe,a.output_dir/"warning-audit",a.prior_cache,True)
 audit_path=a.output_dir/("pseudocode-warning-audit-"+a.stamp+".json");write(audit_path,audited)
 with gzip.open(a.prior_cache,"rt") as f:old_cache=json.load(f)
 with gzip.open(audited["cache"]["path"],"rt") as f:new_cache=json.load(f)
 novel=set(new_cache["bodies"])-set(old_cache["bodies"]);by_sha={};new_reference_count=0
 for image in out["images"]:
  for row in read(image["index_path"])["functions"]:
   if row.get("status")=="written" and row["sha256"] in novel:
    values=new_cache["bodies"][row["sha256"]]
    reference={"image":image["id"],"address":row["address"],"provider_name":row["name"],
      "index_sha256":image["index_sha256"]}
    if row["sha256"] not in by_sha:
     by_sha[row["sha256"]]={"image":image["id"],"address":row["address"],
      "provider_name":row["name"],"body_sha256":row["sha256"],"bytes":values["bytes"],
      "diagnostics":values["counts"],"index_sha256":image["index_sha256"],"references":[]}
    by_sha[row["sha256"]]["references"].append(reference)
    new_reference_count+=1
 new_bodies=sorted(by_sha.values(),key=lambda x:x["body_sha256"])
 require(set(by_sha)==novel,"New cache hashes and canonical references differ")
 metadata={"new_body_count":len(new_bodies),"new_reference_count":new_reference_count,
   "counting_basis":"new_body_count counts newly classified distinct SHA values; new_reference_count counts image/address file observations without reducing the corpus numerator",
   "new_bodies":new_bodies,"baseline_cache_sha256":sha(a.prior_cache),
   "final_cache_sha256":audited["cache"]["sha256"],"snapshot_sha256":sha(snapshot_path),"target_execution":False}
 metadata_path=a.output_dir/("pseudocode-new-body-diagnostics-"+a.stamp+".json");write(metadata_path,metadata)
 delta=compare(a.prior_audit,audit_path,snapshot_path,chain_path,metadata_path)
 write(a.output_dir/("pseudocode-warning-audit-delta-"+a.stamp+".json"),delta)
 command=[sys.executable,str(a.support_dir/"build_remaining_work_ledger.py"),"--snapshot",str(snapshot_path),
  "--universe",str(a.universe),"--output",str(a.output_dir/("remaining-work-ledger-"+a.stamp+".json"))]
 for campaign in a.prior_campaign+[a.campaign]:command+=["--campaign",str(campaign)]
 subprocess.run(command,check=True)
 receipt={"observed_at_utc":datetime.now(timezone.utc).isoformat(),"accepted_images":accepted,
  "campaign_started_at_utc":summary["started_at_utc"],"campaign_finished_at_utc":summary["finished_at_utc"],
  "campaign_elapsed_seconds":(datetime.fromisoformat(summary["finished_at_utc"])-datetime.fromisoformat(summary["started_at_utc"])).total_seconds(),
  "prior_written_files_preserved":sum(r["preservation"]["previous_written_files_preserved"] for r in summary["results"] if r["id"] in accepted),
  "application_counts":application["observed_application_inventory_totals"],"overall_counts":overall["totals"],
  "diagnostic_delta":delta["groups"],"native_workers_remaining":existing_rea_cli(),
  "outputs":[{"name":p.name,"sha256":sha(p),"bytes":p.stat().st_size} for p in sorted(a.output_dir.glob("*.json"))]}
 require(not receipt["native_workers_remaining"],"Unexpected native workers at completion")
 write(a.output_dir/"collection-receipt.json",receipt)
 print(json.dumps({k:v for k,v in receipt.items() if k not in ("diagnostic_delta","outputs")}),flush=True)
if __name__=="__main__":main()
