#!/usr/bin/env python3
"""Golden vectors produced by the Python codecs, replayed by the JavaScript tests."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.ftesc_frame import encode_frame  # noqa: E402
from scripts.ftesc_requests import (  # noqa: E402
    MOTOR_SETUP_MARKER, MOTOR_SIGNAL_SETUP_MARKER, build_control_brake_current_info,
    build_control_current_info, build_control_duty_info, build_control_speed_info,
)
from scripts.ftesc_setup_serializer import encode_setup_block  # noqa: E402


def build() -> dict:
    frames = [bytes([0x11]), bytes(range(1, 200)), bytes(255), bytes(range(256)) * 2]
    controls = []
    for name, builder, values in (
        ("duty", build_control_duty_info, (0, 0.1, -0.123456, 0.000005)),
        ("current", build_control_current_info, (3, -2.5005, 0.0005)),
        ("brake", build_control_brake_current_info, (4.25,)),
        ("speed", build_control_speed_info, (1500, -2500.5)),
    ):
        controls += [{"kind": name, "value": v, "info": builder(v).hex()} for v in values]

    # One setup payload per motor+control pair of the V1.7 tables, with typed test values.
    web = json.loads((ROOT / "app/profiles.json").read_text(encoding="utf-8"))
    profiles = {(r["version"], r["table"]): web["profiles"][r["profile"]]["params"] for r in web["resources"]}
    setups = []
    for motor in ("MotorSetupValueTable_official",):
        data = b""
        expected = []
        for marker, table in ((MOTOR_SETUP_MARKER, motor), (MOTOR_SIGNAL_SETUP_MARKER, "ControlSetupValueTable")):
            items = []
            for index, p in enumerate(profiles[("1.7", table)]):
                item = {"valType": p["vt"], "valueTET": p["tet"]}
                if p["vt"] == 1:
                    shown = float(index % 3 + 1) if p["tet"] != 9 else 0.25 * (index % 9 - 4)
                    item["value_dou"] = shown / p["scale"]
                    item["valDouScl"] = p.get("wire")
                    item["evalScl"] = p["scale"]
                else:
                    shown = index % 3
                    item["value_int"] = shown
                items.append(item)
                expected.append(shown)
            data += encode_setup_block(marker, items)
        setups.append({"motor": motor, "data": data.hex(), "values": expected})

    return {"frames": [{"info": i.hex(), "wire": encode_frame(i).hex()} for i in frames],
            "controls": controls, "setups": setups}


if __name__ == "__main__":
    out = ROOT / "tests/web/vectors.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(build(), separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size} bytes)")
