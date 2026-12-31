from __future__ import annotations

import argparse
import json
from pathlib import Path

from .demo import make_demo_recording
from .io import load_ppgdalia_subject
from .pipeline import analyze_recording
from .reporting import save_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="PulseGuard wearable PPG quality and cardiovascular analytics")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--subject", type=Path, help="Path to one trusted official PPG-DaLiA subject pickle, e.g. data/raw/S1/S1.pkl")
    source.add_argument("--demo", action="store_true", help="Run the clearly labelled synthetic demo (no dataset download needed)")
    parser.add_argument("--output", type=Path, default=Path("results/latest"), help="Output directory (default: results/latest)")
    parser.add_argument("--max-duration", type=float, default=600.0, help="Maximum seconds to analyse; use 0 for full recording (default: 600)")
    parser.add_argument("--window-seconds", type=float, default=8.0, help="Window duration for HR/SQI (default: 8 seconds)")
    parser.add_argument("--step-seconds", type=float, default=2.0, help="Step between analysis windows (default: 2 seconds)")
    parser.add_argument("--quality-threshold", type=float, default=0.70, help="Heuristic score threshold for usable segments (default: 0.70)")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    recording = make_demo_recording(duration_s=max(360.0, args.max_duration if args.max_duration > 0 else 360.0)) if args.demo else load_ppgdalia_subject(args.subject)
    if args.max_duration > 0:
        recording = recording.truncate(args.max_duration)
    result = analyze_recording(recording, window_seconds=args.window_seconds, step_seconds=args.step_seconds, quality_threshold=args.quality_threshold)
    out = save_report(result, args.output)
    print(json.dumps(result["summary"], indent=2, default=str))
    print(f"\nReports written to: {out.resolve()}")


if __name__ == "__main__":
    main()
