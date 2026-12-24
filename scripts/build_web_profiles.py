#!/usr/bin/env python3
"""Generate app/profiles.json from the recovered XML profiles and Qt resource bindings.

Only interoperability data is kept (ids, names, types, ranges, enum labels,
grouping); the vendor HTML help text is not copied.
"""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.restore_payloads import restore_payload  # noqa: E402


def _num(element: ET.Element, tag: str) -> float | None:
    text = (element.findtext(tag) or "").strip()
    return float(text) if text else None


def parse_profile(path: Path) -> dict:
    root = ET.parse(path).getroot()
    values = root.find("Values")
    groups: dict[str, str] = {}
    for cluster in root.iterfind("Clustering/cluster"):
        for sub in cluster.iterfind("subcluster"):
            title = sub.findtext("subclusterName") or cluster.findtext("clusterName")
            for value in sub.iterfind("subclusterValues/value"):
                groups.setdefault(value.text, title)
    params = []
    for node in root.iterfind("ValueSeque/seque"):
        item = values.find(node.text)
        val_type = int(item.findtext("valType"))
        tet = (item.findtext("valueTET") or "").strip()
        param = {"id": node.text, "name": item.findtext("valName") or node.text,
                 "vt": val_type, "tet": int(tet) if tet else None,
                 "group": groups.get(node.text, "Other")}
        default = (item.findtext("value_dou" if val_type == 1 else "value_int") or "").strip()
        param["def"] = float(default) if default else 0
        if val_type in (1, 2):
            suffix = "dou" if val_type == 1 else "int"
            scale = (_num(item, "evalScl") or 1.0) if val_type == 1 else 1.0
            # Vendor ranges are in wire (SI) units, e.g. deadband 0..0.25 shown as 0..25 %.
            for key, tag in (("min", "minimum"), ("max", "maximum")):
                bound = _num(item, f"{tag}_{suffix}")
                param[key] = None if bound is None else float(f"{bound * scale:.10g}")
            param["scale"] = scale
            if param["tet"] in (7, 8):  # wire integer uses valDouScl, the display uses evalScl
                param["wire"] = _num(item, "valDouScl") or scale
        else:
            param["options"] = [e.text or "" for e in item.findall("elistName")]
        if (item.findtext("onlyread") or "").strip() == "1":
            param["readonly"] = True
        params.append(param)
    return {"params": params}


def build() -> dict:
    for payload in (ROOT / "embedded-xml/original").glob("*.gz.b64"):
        restore_payload(payload)
    bindings = json.loads((ROOT / "analysis-data/windows-v1_7-named-profile-bindings.json")
                          .read_text(encoding="utf-8"))["bindings"]
    profiles: dict[str, dict] = {}
    resources: list[dict] = []
    for binding in bindings:
        name = binding["catalog_profile_file"]
        profiles.setdefault(name, parse_profile(ROOT / "embedded-xml/original" / name))
        _, _, version, table = binding["resource_path"].split("/")
        resources.append({"version": version, "table": table.removesuffix(".xml"), "profile": name})
    return {"resources": resources, "profiles": profiles}


if __name__ == "__main__":
    out = ROOT / "app/profiles.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(build(), ensure_ascii=False, separators=(",", ":")) + "\n",
                   encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size} bytes)")
