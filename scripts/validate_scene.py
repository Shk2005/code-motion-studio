#!/usr/bin/env python3
"""Validate a Code Motion Studio project before burning render time."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def validate_project(project_dir: Path) -> dict:
    checks: list[dict] = []
    brief_path = project_dir / "brief.json"
    scene_path = project_dir / "scene.html"

    def add(name: str, passed: bool, detail: str, severity: str = "error") -> None:
        checks.append({"check": name, "status": "PASS" if passed else ("WARN" if severity == "warn" else "FAIL"), "detail": detail})

    # 1. Required files
    add("Required files", brief_path.exists() and scene_path.exists(), f"brief.json={brief_path.exists()}, scene.html={scene_path.exists()}")

    # 2. Brief schema & timeline continuity
    if brief_path.exists():
        try:
            brief = json.loads(brief_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            add("Valid brief.json", False, f"JSON parse error: {exc}")
            brief = None

        if isinstance(brief, dict):
            dur = float(brief.get("durationSec", 0) or 0)
            fps = int(brief.get("fps", 0) or 0)
            w = int(brief.get("width", 0) or 0)
            h = int(brief.get("height", 0) or 0)
            add("Canvas & FPS", w >= 480 and h >= 480 and fps in {24, 25, 30, 50, 60} and dur > 0, f"{w}x{h} @ {fps}fps, {dur}s")

            shots = brief.get("shots", [])
            if not isinstance(shots, list) or not shots:
                add("Shots timeline", False, "brief.json must include at least one shot")
            else:
                overlaps = []
                dense_shots = []
                prev_end = 0.0
                for idx, shot in enumerate(shots):
                    s = float(shot.get("start", -1))
                    e = float(shot.get("end", -1))
                    if s < 0 or e <= s:
                        overlaps.append(f"shot {shot.get('id', idx)} invalid range ({s}..{e})")
                    if idx > 0 and s < prev_end - 1e-6:
                        overlaps.append(f"shot {shot.get('id', idx)} overlaps previous shot")
                    prev_end = e
                    words = len(f"{shot.get('headline', '')} {shot.get('subline', '')}".split())
                    if words > 18:
                        dense_shots.append(f"shot {shot.get('id', idx)} has {words} words (target <= 18)")

                add("Timeline continuity", len(overlaps) == 0, "All shots monotonic with zero overlaps" if not overlaps else "; ".join(overlaps))
                add("Copy density", len(dense_shots) == 0, "All shots concise and scannable" if not dense_shots else "; ".join(dense_shots), severity="warn")

    # 3. Deterministic scene.html contract
    if scene_path.exists():
        html_src = scene_path.read_text(encoding="utf-8", errors="replace")
        has_dur = bool(re.search(r"window\.DUR\s*=", html_src))
        has_render = bool(re.search(r"window\.renderAt\s*=", html_src))
        has_render_mode = "render" in html_src
        add("Deterministic renderAt(t) contract", has_dur and has_render, f"window.DUR={has_dur}, window.renderAt={has_render}")
        add("Render mode UI guard", has_render_mode, "Supports ?render=1 flag to hide preview scrubber", severity="warn")

        # Warn on non-deterministic timing patterns inside renderAt
        render_match = re.search(r"window\.renderAt\s*=\s*function[\s\S]*?\n\};", html_src)
        if render_match:
            body = render_match.group(0)
            nondet = [tok for tok in ("Date.now(", "performance.now(", "Math.random(") if tok in body]
            add("Deterministic math inside renderAt", len(nondet) == 0, "Pure function of timestamp t" if not nondet else f"Found non-deterministic calls: {', '.join(nondet)}")

    fails = sum(1 for c in checks if c["status"] == "FAIL")
    warns = sum(1 for c in checks if c["status"] == "WARN")
    return {"project": str(project_dir), "passed": fails == 0, "fails": fails, "warns": warns, "checks": checks}


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a Code Motion Studio project.")
    parser.add_argument("project_dir", help="Path to project directory containing brief.json and scene.html")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    result = validate_project(Path(args.project_dir).resolve())
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for c in result["checks"]:
            print(f"[{c['status']}] {c['check']}: {c['detail']}")
        verdict = "PASS" if result["passed"] else "FAIL"
        print(f"\nResult: {verdict} ({result['fails']} fails, {result['warns']} warnings)")

    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
