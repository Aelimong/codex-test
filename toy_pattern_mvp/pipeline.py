from __future__ import annotations

from dataclasses import dataclass, asdict
from math import cos, pi, sin
from pathlib import Path
import json

from .exporters import export_dxf, export_pdf_a3


@dataclass
class PatternConfig:
    width_mm: float = 180.0
    depth_mm: float = 160.0
    height_mm: float = 240.0
    gores: int = 6
    split_equator: bool = True
    seam_allowance_mm: float = 6.0
    resolution_v: int = 20


@dataclass
class Panel:
    name: str
    points: list[tuple[float, float]]


def _build_gore_panel(
    rx: float,
    ry: float,
    rz: float,
    theta0: float,
    theta1: float,
    z0: float,
    z1: float,
    samples_v: int,
    name: str,
) -> Panel:
    points: list[tuple[float, float]] = []

    for i in range(samples_v + 1):
        t = i / samples_v
        phi = z0 + (z1 - z0) * t
        r = cos(phi)
        x = rx * r * cos(theta0)
        y = ry * r * sin(theta0)
        z = rz * sin(phi)
        points.append((x + y * 0.15, z))

    for i in range(samples_v, -1, -1):
        t = i / samples_v
        phi = z0 + (z1 - z0) * t
        r = cos(phi)
        x = rx * r * cos(theta1)
        y = ry * r * sin(theta1)
        z = rz * sin(phi)
        points.append((x + y * 0.15, z))

    return Panel(name=name, points=points)


def _centroid(points: list[tuple[float, float]]) -> tuple[float, float]:
    sx = sum(p[0] for p in points)
    sy = sum(p[1] for p in points)
    n = len(points)
    return sx / n, sy / n


def _add_seam_allowance(points: list[tuple[float, float]], mm: float) -> list[tuple[float, float]]:
    cx, cy = _centroid(points)
    expanded: list[tuple[float, float]] = []
    for x, y in points:
        vx, vy = x - cx, y - cy
        length = max((vx * vx + vy * vy) ** 0.5, 1e-6)
        expanded.append((x + mm * vx / length, y + mm * vy / length))
    return expanded


def generate_panels(config: PatternConfig) -> list[Panel]:
    rx = config.width_mm / 2
    ry = config.depth_mm / 2
    rz = config.height_mm / 2

    bands = [(-pi / 2, 0), (0, pi / 2)] if config.split_equator else [(-pi / 2, pi / 2)]
    panels: list[Panel] = []

    for band_idx, (z0, z1) in enumerate(bands):
        for i in range(config.gores):
            t0 = 2 * pi * i / config.gores
            t1 = 2 * pi * (i + 1) / config.gores
            base = _build_gore_panel(
                rx,
                ry,
                rz,
                t0,
                t1,
                z0,
                z1,
                samples_v=config.resolution_v,
                name=f"panel_b{band_idx+1}_g{i+1}",
            )
            with_sa = _add_seam_allowance(base.points, config.seam_allowance_mm)
            panels.append(Panel(name=base.name, points=with_sa))

    return panels


def _layout_panels(panels: list[Panel]) -> list[Panel]:
    laid_out: list[Panel] = []
    x_cursor = 0.0
    y_cursor = 0.0
    row_height = 0.0
    max_row_width = 360.0

    for panel in panels:
        min_x = min(p[0] for p in panel.points)
        max_x = max(p[0] for p in panel.points)
        min_y = min(p[1] for p in panel.points)
        max_y = max(p[1] for p in panel.points)
        w = max_x - min_x
        h = max_y - min_y

        if x_cursor + w > max_row_width:
            x_cursor = 0.0
            y_cursor += row_height + 20.0
            row_height = 0.0

        translated = [(x - min_x + x_cursor, y - min_y + y_cursor) for x, y in panel.points]
        laid_out.append(Panel(name=panel.name, points=translated))

        x_cursor += w + 20.0
        row_height = max(row_height, h)

    return laid_out


def run_pipeline(config: PatternConfig, output_dir: str | Path) -> dict:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    panels = generate_panels(config)
    laid_out = _layout_panels(panels)

    dxf_path = output / "pattern.dxf"
    pdf_path = output / "pattern_a3.pdf"
    json_path = output / "pattern.json"

    export_dxf(laid_out, dxf_path)
    export_pdf_a3(laid_out, pdf_path)

    payload = {
        "config": asdict(config),
        "panels": [{"name": p.name, "points": p.points} for p in laid_out],
        "artifacts": {
            "dxf": str(dxf_path),
            "pdf": str(pdf_path),
        },
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload
