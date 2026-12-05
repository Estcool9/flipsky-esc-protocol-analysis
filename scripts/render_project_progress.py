#!/usr/bin/env python3
"""Render the README progress block, SVG and scorecard from scoped evidence.

This tool does not assess readiness. It preserves the explicitly historical
work-package estimates and derives measured export counters from hash-bound
snapshots. --check is read-only and fails on stale generated files.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import html
import json
from decimal import Decimal
from pathlib import Path

START = "<!-- BEGIN GENERATED PROJECT PROGRESS -->"
END = "<!-- END GENERATED PROJECT PROGRESS -->"
CONFIG = "analysis-data/project-progress.json"


def number(value):
    if isinstance(value, bool):
        raise ValueError("Boolean is not a progress value")
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError("Progress values must be finite")
    return result


def percent(numerator, denominator, digits=6):
    if denominator <= 0 or not 0 <= numerator <= denominator:
        raise ValueError("Invalid measured fraction")
    formatted = f"{number(numerator) * 100 / number(denominator):.{digits}f}"
    return formatted.rstrip("0").rstrip(".") if "." in formatted else formatted


def file_at(root, value):
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"Expected repository-relative path: {value}")
    resolved = (root / relative).resolve()
    if not resolved.is_relative_to(root.resolve()) or not resolved.is_file():
        raise ValueError(f"Missing repository evidence: {value}")
    return resolved


def read_json(root, path, digest=None):
    raw = file_at(root, path).read_bytes()
    if digest and hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Evidence SHA-256 mismatch: {path}")
    return json.loads(raw)


def load_model(root):
    cfg = read_json(root, CONFIG)
    if cfg["schema_version"] != 1:
        raise ValueError("Unsupported dashboard schema")
    readiness = cfg["readiness"]
    if readiness["assessment_kind"] != "historical_estimate":
        raise ValueError("A new assessment needs an explicit scoring implementation")
    packages = readiness["packages"]
    if not packages or len({p["id"] for p in packages}) != len(packages):
        raise ValueError("Missing or repeated work-package identities")
    total = Decimal(0)
    earned = Decimal(0)
    for p in packages:
        weight = number(p["weight_points"])
        progress = number(p["baseline_percent"])
        if weight <= 0 or not 0 <= progress <= 100:
            raise ValueError(f"Invalid work-package estimate: {p['id']}")
        total += weight
        earned += weight * progress / 100
        for _, path in p["evidence"]:
            file_at(root, path)
    measurement = cfg["measurements"]
    app = read_json(root, measurement["application_progress"], measurement["application_progress_sha256"])
    universe = read_json(root, measurement["application_universe"], measurement["application_universe_sha256"])
    snapshot = read_json(root, measurement["corpus_manifest"], measurement["corpus_sha256"])
    audit = read_json(root, measurement["diagnostic_audit"], measurement["diagnostic_sha256"])
    for name, value in [("application", app), ("diagnostic", audit)]:
        if value["snapshot_sha256"] != measurement["corpus_sha256"]:
            raise ValueError(f"{name} report belongs to a different snapshot")
    if app["snapshot_time_utc"] != snapshot["consolidated_at_utc"]:
        raise ValueError("Application timestamp differs from canonical snapshot")
    if app["universe_sha256"] != measurement["application_universe_sha256"]:
        raise ValueError("Application report belongs to a different image cohort")
    observed = {row["id"]: row for row in snapshot["images"]}
    cohort = {row["id"]: row for row in universe["images"]}
    application = {row["id"]: row for row in app["images"]}
    if len(observed) != len(snapshot["images"]) or len(cohort) != len(universe["images"]):
        raise ValueError("Repeated canonical image identity")
    if len(application) != len(app["images"]) or set(application) != set(cohort):
        raise ValueError("Application report differs from the canonical image cohort")
    if len(observed) != snapshot["totals_across_images"]["image_exports"]:
        raise ValueError("Snapshot image count disagrees with observations")
    canonical_all = Counter()
    for row in observed.values():
        canonical_all.update(row["status_counts"])
        if row["issues"] or not row["index_matches_measurement_now"]:
            raise ValueError("Unverified canonical observation")
        if not row["all_unfiltered_provider_inventory_rows_accounted_for"]:
            raise ValueError("Unaccounted canonical provider inventory")
        if row["verified_written_files"] != row["status_counts"].get("written", 0):
            raise ValueError("Canonical written/verified counts differ")
    if dict(canonical_all) != snapshot["totals_across_images"]["status_counts"]:
        raise ValueError("Aggregate snapshot counters differ from observations")
    canonical_app = Counter()
    distribution_counts = {}
    export_ids = set()
    for image_id, row in application.items():
        identity = cohort[image_id]
        if row["export_id"] in export_ids:
            raise ValueError("An export is counted for more than one application image")
        export_ids.add(row["export_id"])
        canonical = observed[row["export_id"]]
        for field in ("target_sha256", "analysis_profile_digest", "provider"):
            if row[field] != canonical[field]:
                raise ValueError(f"Application/canonical {field} mismatch: {image_id}")
        if row["target_sha256"] != identity["target_sha256"] or row["distribution_id"] != identity["distribution_id"]:
            raise ValueError(f"Application/cohort identity mismatch: {image_id}")
        if row["issues"] or row["measured_export"] is not True:
            raise ValueError("Unverified application observation")
        status = canonical["status_counts"]
        native_rows = sum(v for key, v in status.items() if key != "external")
        if row["native_inventory_rows"] != native_rows or row["verified_bodies"] != canonical["verified_written_files"]:
            raise ValueError(f"Application row counters differ from snapshot: {image_id}")
        if row["failed_or_unavailable"] != native_rows - row["verified_bodies"]:
            raise ValueError(f"Application residual counters differ: {image_id}")
        canonical_app.update(status)
        d = distribution_counts.setdefault(row["distribution_id"], {"images": 0, "measured_images": 0})
        d["images"] += 1
        d["measured_images"] += int(row["measured_export"])
    if distribution_counts != app["distributions"]:
        raise ValueError("Distribution/image counts do not reconcile")
    if app["image_inventory_fraction"]["numerator"] != sum(int(x["measured_export"]) for x in application.values()):
        raise ValueError("Measured-image numerator disagrees with image rows")
    observed_app_totals = app["observed_application_inventory_totals"]
    canonical_native = sum(v for key, v in canonical_app.items() if key != "external")
    if observed_app_totals["native_inventory_rows"] != canonical_native:
        raise ValueError("Application denominator differs from canonical observations")
    if observed_app_totals["verified_written_files"] != canonical_app["written"]:
        raise ValueError("Application verified total differs from canonical observations")
    if observed_app_totals["failed_rows"] != canonical_app["failed"]:
        raise ValueError("Application failure total differs from canonical observations")
    if app["whole_software_percent"] is not None or app["semantic_coverage"] != "unknown":
        raise ValueError("Whole-software coverage requires a separate reviewed method")
    if audit["semantic_coverage"] != "unknown":
        raise ValueError("Diagnostic motifs cannot measure semantic completion")
    body = app["observed_application_inventory_body_fraction"]
    inventory = app["image_inventory_fraction"]
    totals = app["observed_application_inventory_totals"]
    all_totals = snapshot["totals_across_images"]
    statuses = all_totals["status_counts"]
    if all_totals["images_with_integrity_issues"] != 0:
        raise ValueError("Snapshot has unresolved integrity issues")
    if totals["unavailable_rows"] or body["unavailable_reasons"]:
        raise ValueError("Application denominator is incomplete")
    if body["numerator"] != totals["verified_written_files"]:
        raise ValueError("Application numerator disagrees with verified files")
    if body["denominator"] != totals["native_inventory_rows"]:
        raise ValueError("Application denominator disagrees with inventory")
    if body["denominator"] != body["numerator"] + totals["failed_rows"]:
        raise ValueError("Application rows do not reconcile")
    if inventory["denominator"] != len(app["images"]):
        raise ValueError("Image cohort does not reconcile")
    if audit["groups"]["principal_applications"]["written_files"] != body["numerator"]:
        raise ValueError("Diagnostic/application counts disagree")
    if statuses["written"] != all_totals["verified_written_files"]:
        raise ValueError("Aggregate numerator disagrees with verified files")
    if statuses["written"] != body["numerator"] + audit["groups"]["wrappers"]["written_files"]:
        raise ValueError("Application and wrapper counts do not reconcile")
    for value in (body, inventory):
        if abs(number(percent(value["numerator"], value["denominator"])) -
               number(value["percent"])) > Decimal("0.000001"):
            raise ValueError("Stored and calculated percentages disagree")
    sessions = measurement["validated_hardware_sessions"]
    if isinstance(sessions, bool) or not isinstance(sessions, int) or sessions < 0:
        raise ValueError("Invalid hardware session count")
    file_at(root, measurement["hardware_record"])
    return {
        "config": cfg, "packages": packages, "weight": total, "earned": earned,
        "readiness_percent": earned * 100 / total,
        "app_written": body["numerator"], "app_total": body["denominator"],
        "app_percent": percent(body["numerator"], body["denominator"]),
        "app_failed": totals["failed_rows"],
        "images": inventory["numerator"], "image_total": inventory["denominator"],
        "distributions": len(app["distributions"]),
        "all_written": statuses["written"],
        "all_total": sum(v for k, v in statuses.items() if k != "external"),
        "all_failed": statuses["failed"],
        "wrapper_failed": statuses["failed"] - totals["failed_rows"],
        "external": statuses["external"],
        "diagnostic_files": audit["groups"]["principal_applications"]["files_with_any_diagnostic"],
        "sessions": sessions, "snapshot_time": app["snapshot_time_utc"],
    }


def svg(model):
    m = model
    readiness = f"{m['readiness_percent']:.1f}"
    fill_width = Decimal(1056) * m["readiness_percent"] / 100
    date = html.escape(m["config"]["displayed_on"])
    description = html.escape(
        f"Historical replacement readiness {readiness} percent, "
        f"{m['earned']:.1f} of {m['weight']} points. "
        f"Verified application body files {m['app_written']} of {m['app_total']}, "
        f"{m['app_percent']} percent of discovered inventory. "
        f"{m['images']} of {m['image_total']} principal images measured. "
        f"{m['sessions']} validated hardware sessions. Semantic completeness unknown."
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="360" viewBox="0 0 1120 360" role="img" aria-labelledby="title description">
  <title id="title">Flipsky research progress: historical readiness {readiness}%</title>
  <desc id="description">{description}</desc>
  <defs>
    <linearGradient id="surface" x2="1" y2="1"><stop stop-color="#111e35"/><stop offset="1" stop-color="#0b1322"/></linearGradient>
    <linearGradient id="progress"><stop stop-color="#33bed0"/><stop offset="1" stop-color="#8ae5b9"/></linearGradient>
  </defs>
  <rect width="1120" height="360" rx="20" fill="url(#surface)"/>
  <g font-family="Arial, Helvetica, sans-serif">
    <text x="32" y="34" fill="#85dacc" font-size="12" font-weight="700" letter-spacing="2">FLIPSKY · RESEARCH PROGRESS</text>
    <text x="1088" y="34" fill="#a5b6d0" font-size="12" text-anchor="end">DISPLAYED {date}</text>
    <text x="32" y="80" fill="#f3f7ff" font-size="28" font-weight="700">Open-source client readiness</text>
    <text x="32" y="107" fill="#bdcbe0" font-size="15">Historical weighted baseline · full desktop replacement scope</text>
    <text x="1088" y="96" fill="#8ae5b9" font-size="58" font-weight="700" text-anchor="end">{readiness}%</text>
    <rect x="32" y="132" width="1056" height="14" rx="7" fill="#29364c"/>
    <rect x="32" y="132" width="{fill_width:.3f}" height="14" rx="7" fill="url(#progress)"/>
    <text x="32" y="174" fill="#ecf3ff" font-size="16" font-weight="700">{m['earned']:.1f} / {m['weight']} points</text>
    <text x="1088" y="174" fill="#a5b6d0" font-size="13" text-anchor="end">Includes desktop UI, live transports and hardware validation</text>
    <g fill="#16233a" stroke="#304058"><rect x="32" y="196" width="336" height="130" rx="12"/><rect x="392" y="196" width="336" height="130" rx="12"/><rect x="752" y="196" width="336" height="130" rx="12"/></g>
    <g fill="#b9c9e0" font-size="11" font-weight="700" letter-spacing="1.2"><text x="48" y="220">APPLICATION EXPORTS</text><text x="408" y="220">PRINCIPAL IMAGE COVERAGE</text><text x="768" y="220">HARDWARE VALIDATION</text></g>
    <text x="48" y="261" fill="#69d5e4" font-size="31" font-weight="700">{m['app_percent']}%</text>
    <text x="408" y="261" fill="#f3f7ff" font-size="32" font-weight="700">{m['images']} / {m['image_total']} images</text>
    <text x="768" y="261" fill="#f4c778" font-size="32" font-weight="700">{m['sessions']} sessions</text>
    <g fill="#d2dded" font-size="14"><text x="48" y="286">{m['app_written']:,} / {m['app_total']:,} verified files</text><text x="408" y="286">{m['distributions']} distinct supplied distributions</text><text x="768" y="286">Semantic completeness: unknown</text></g>
    <g fill="#a5b6d0" font-size="12"><text x="48" y="308">Discovered provider inventory only</text><text x="408" y="308">Windows · Android · macOS</text><text x="768" y="308">Evidence required per device and scenario</text></g>
    <text x="32" y="348" fill="#91a7c7" font-size="11">Scoped indicators · definitions, evidence and remaining work in the scorecard below</text>
  </g>
</svg>
"""


def cell(text):
    return str(text).replace("|", r"\|").replace("\n", " ")


def table(model, detail=False):
    lines = [
        "| Work package | Weight (points) | Baseline estimate | Earned points | Evidence and remaining work |",
        "|---|---:|---:|---:|---|",
    ]
    for p in model["packages"]:
        destination = f"#{p['id']}" if detail else f"docs/PROJECT_PROGRESS.md#{p['id']}"
        earned = number(p["weight_points"]) * number(p["baseline_percent"]) / 100
        note = f"{p['completed']} **Remaining scope:** {p['remaining']}"
        lines.append(f"| [{cell(p['label'])}]({destination}) | {p['weight_points']} | {p['baseline_percent']}% | {earned:.1f} | {cell(note)} |")
    lines.append(f"| **Weighted historical estimate** | **{model['weight']}** | **{model['readiness_percent']:.1f}%** | **{model['earned']:.1f}** | **Relative weights total {model['weight']} points.** |")
    return "\n".join(lines)


def measurement_table(m, prefix=""):
    app_path = prefix + m["config"]["measurements"]["application_progress"]
    corpus_path = prefix + m["config"]["measurements"]["corpus_manifest"]
    return "\n".join([
        "| Measured indicator | Result | Scope |",
        "|---|---:|---|",
        f"| Principal images with a measured export | **{m['images']} / {m['image_total']}** | {m['distributions']} supplied distributions; [image inventory]({app_path}) |",
        f"| Verified application body files | **{m['app_written']:,} / {m['app_total']:,} · {m['app_percent']}%** | Provider-discovered nonexternal rows; {m['app_failed']} remaining failures |",
        f"| Applications plus Windows wrappers | **{m['all_written']:,} / {m['all_total']:,} · {percent(m['all_written'],m['all_total'])}%** | {m['wrapper_failed']} wrapper failures tracked separately; [snapshot]({corpus_path}) |",
        f"| Validated hardware sessions | **{m['sessions']}** | Exact device/firmware/transport outcomes required |",
        "| Whole-software semantic reconstruction | **Unknown** | No complete reviewed denominator or equivalence proof |",
    ])


def readme_block(m):
    return "\n".join([
        START, "## Project progress", "",
        "[![Project progress: historical readiness, measured exports and hardware validation](docs/assets/project-progress.svg)](docs/PROJECT_PROGRESS.md)", "",
        m["config"]["goal"], "",
        f"**Historical readiness baseline: {m['readiness_percent']:.1f}% — {m['earned']:.1f} / {m['weight']} points.** "
        "The package estimates below are inherited from the earlier assessment. New export counts do not automatically rescore product readiness.", "",
        "### Measured coverage", "", measurement_table(m), "",
        f"Measurement snapshot: **{m['snapshot_time']}**. File hashes establish identity; "
        f"the separate diagnostic audit flags **{m['diagnostic_files']:,} application files** for review. "
        "Neither measure establishes complete function discovery or semantic correctness.", "",
        "### Detailed work packages", "", table(m), "",
        f"**Calculation:** sum(weight × baseline estimate / 100) = **{m['earned']:.1f} points**; "
        f"{m['earned']:.1f} / {m['weight']} × 100 = **{m['readiness_percent']:.6f}%**, displayed as **{m['readiness_percent']:.1f}%**. "
        "Weights are relative points, so they do not need to total 100.", "",
        "**Desktop status:** the 20% historical credit covers architecture and offline foundations; "
        "a desktop shell and live serial/BLE integration are still to be implemented.", "",
        "[Evidence, acceptance criteria and update rules](docs/PROJECT_PROGRESS.md) · "
        "[Native export dashboard](docs/DECOMPILATION_PROGRESS.md) · "
        "[Remaining reconstruction work](docs/RECONSTRUCTION_REMAINING_WORK_2026-12-05.md)", END,
    ])


def scorecard(m):
    cfg = m["config"]
    lines = [
        "# Project progress and acceptance criteria", "",
        "<!-- Generated by scripts/render_project_progress.py; edit analysis-data/project-progress.json. -->", "",
        "[Back to the README](../README.md)", "",
        "![Project progress](assets/project-progress.svg)", "",
        cfg["goal"], "",
        "## Meaning of the indicators", "",
        f"The **{m['readiness_percent']:.1f}% readiness baseline** is a historical estimate of a complete desktop replacement, including live transports and hardware validation. "
        f"Its {m['earned']:.1f} earned points are divided by {m['weight']} relative-weight points. "
        "It is not a new assessment inferred from the latest decompiler output.", "",
        cfg["readiness"]["baseline_date_note"], "",
        "Export coverage counts hash-verified generated body files in provider-discovered nonexternal inventories. "
        "Image coverage counts the explicit principal-image cohort. Neither proves complete source recovery, "
        "complete function discovery, correct pseudocode or functional equivalence. Dependencies/resources beyond "
        "that cohort remain separately scoped.", "",
        measurement_table(m, "../"), "",
        f"The measured snapshot is **{m['snapshot_time']}**, SHA-256 **{cfg['measurements']['corpus_sha256']}**. "
        f"The {m['external']:,} external rows are separate from the export denominator. "
        f"The diagnostic audit flags {m['diagnostic_files']:,} application files; diagnostic categories overlap, "
        "may include false positives, and are not subtracted to manufacture a semantic percentage.", "",
        "## Historical work-package scorecard", "", table(m, detail=True), "",
        f"Calculation: **{m['earned']:.1f} / {m['weight']} × 100 = {m['readiness_percent']:.6f}%**. "
        "Values labeled 100% complete only their stated historical scope. "
        "The desktop package's 20% credits architecture, adapter boundaries and offline foundations; "
        "the desktop shell and live serial/BLE integrations are not implemented.", "",
        "## Evidence and forward acceptance criteria", "",
        "The following criteria guide future work. They are not retroactively claimed as the method that produced the historical estimates.", "",
    ]
    for index, p in enumerate(m["packages"], 1):
        lines.extend([
            f'<a id="{p["id"]}"></a>', "",
            f"### {index}. {p['label']}", "",
            f"**Historical estimate:** {p['baseline_percent']}%; **relative weight:** {p['weight_points']} points.", "",
            f"**Established scope:** {p['completed']}", "",
            f"**Remaining:** {p['remaining']}", "",
            f"**Acceptance evidence:** {p['acceptance']}", "",
            "**Sources:** " + " · ".join(f"[{label}](../{path})" for label, path in p["evidence"]), "",
        ])
    lines.extend([
        "## Update rules", "",
        "1. Add native measurements only after successful receipt validation, preserved prior-file hashes and an explicit unchanged or explained denominator.",
        "2. Update the application report, corpus manifest and diagnostic audit together; the generator checks their SHA-256 association and reconciles their counters.",
        "3. Keep hardware observations separately sourced. An untested model/firmware/transport/scenario remains unknown.",
        "4. Reassess readiness only with a documented scope, method, acceptance evidence and a per-package explanation of changed estimates. New pseudocode files alone do not change it.",
        "5. Regenerate the dashboard and scorecard with the command below. CI rejects stale numbers or assets.", "",
        chr(96)*3 + "bash",
        "python scripts/render_project_progress.py --root .",
        "python scripts/render_project_progress.py --root . --check",
        chr(96)*3, "",
        "The generator uses only the Python standard library and local repository evidence. "
        "It does not fetch dynamic badges or execute analyzed binaries.", "",
        "## Presentation history", "",
    ])
    for event in cfg["history"]:
        lines.append(f"- **{event['date']}:** {event['change']}")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--check", action="store_true", help="Read-only stale-output and evidence checks")
    args = parser.parse_args()
    root = args.root.resolve()
    model = load_model(root)
    readme = file_at(root, "README.md").read_text(encoding="utf-8")
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise ValueError("README needs exactly one generated progress block")
    start = readme.index(START)
    end = readme.index(END, start) + len(END)
    outputs = {
        "README.md": readme[:start] + readme_block(model) + readme[end:],
        "docs/assets/project-progress.svg": svg(model),
        "docs/PROJECT_PROGRESS.md": scorecard(model),
    }
    stale = []
    for path, content in outputs.items():
        target = root / path
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != content:
                stale.append(path)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
    if stale:
        raise SystemExit("Stale generated progress files: " + ", ".join(stale))
    print(json.dumps({
        "mode": "check" if args.check else "write",
        "readiness_percent": f"{model['readiness_percent']:.1f}",
        "earned_points": str(model["earned"]),
        "weight_points": str(model["weight"]),
        "application_files": [model["app_written"], model["app_total"]],
        "application_percent": model["app_percent"],
        "remaining_application_failures": model["app_failed"],
        "outputs": list(outputs),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
