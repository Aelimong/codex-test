from __future__ import annotations

import argparse
import json

from .pipeline import PatternConfig, run_pipeline


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TuYi-style toy pattern MVP")
    p.add_argument("--output-dir", default="out")
    p.add_argument("--width-mm", type=float, default=180.0)
    p.add_argument("--depth-mm", type=float, default=160.0)
    p.add_argument("--height-mm", type=float, default=240.0)
    p.add_argument("--gores", type=int, default=6)
    p.add_argument("--split-equator", action="store_true")
    p.add_argument("--seam-allowance-mm", type=float, default=6.0)
    p.add_argument("--resolution-v", type=int, default=20)
    return p


def main() -> None:
    args = build_parser().parse_args()
    config = PatternConfig(
        width_mm=args.width_mm,
        depth_mm=args.depth_mm,
        height_mm=args.height_mm,
        gores=args.gores,
        split_equator=args.split_equator,
        seam_allowance_mm=args.seam_allowance_mm,
        resolution_v=args.resolution_v,
    )
    result = run_pipeline(config, args.output_dir)
    print(json.dumps(result["artifacts"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
