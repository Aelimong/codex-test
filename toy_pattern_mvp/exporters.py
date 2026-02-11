from __future__ import annotations

from pathlib import Path


def _iter_entities(panels):
    for panel in panels:
        yield panel.name, panel.points


def export_dxf(panels, path: str | Path) -> None:
    path = Path(path)
    out: list[str] = []

    def add(code: int, value: str | int | float):
        out.append(str(code))
        out.append(str(value))

    add(0, "SECTION")
    add(2, "HEADER")
    add(9, "$INSUNITS")
    add(70, 4)
    add(0, "ENDSEC")

    add(0, "SECTION")
    add(2, "ENTITIES")

    for name, points in _iter_entities(panels):
        add(0, "LWPOLYLINE")
        add(8, "CUT")
        add(90, len(points))
        add(70, 1)
        for x, y in points:
            add(10, round(x, 4))
            add(20, round(y, 4))
        min_x = min(x for x, _ in points)
        min_y = min(y for _, y in points)
        add(0, "TEXT")
        add(8, "TEXT")
        add(10, round(min_x, 4))
        add(20, round(min_y - 8, 4))
        add(40, 2.5)
        add(1, name)

    add(0, "ENDSEC")
    add(0, "EOF")

    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def export_pdf_a3(panels, path: str | Path) -> None:
    """Minimal PDF vector writer for A3 (420x297mm), single page tiled data."""
    path = Path(path)

    page_w_pt = 1190.55
    page_h_pt = 841.89
    scale = 72.0 / 25.4

    commands: list[str] = ["0.3 w"]
    for name, points in _iter_entities(panels):
        if not points:
            continue
        x0, y0 = points[0]
        commands.append(f"{x0*scale:.2f} {y0*scale:.2f} m")
        for x, y in points[1:]:
            commands.append(f"{x*scale:.2f} {y*scale:.2f} l")
        commands.append("h S")

        min_x = min(x for x, _ in points)
        min_y = min(y for _, y in points)
        label = name.replace("(", "[").replace(")", "]")
        commands.append("BT /F1 8 Tf")
        commands.append(f"{min_x*scale:.2f} {(min_y-6)*scale:.2f} Td ({label}) Tj ET")

    stream = "\n".join(commands).encode("latin-1", errors="ignore")

    objects: list[bytes] = []
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objects.append(
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_w_pt:.2f} {page_h_pt:.2f}] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>".encode(
            "ascii"
        )
    )
    objects.append(f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    pdf = bytearray(b"%PDF-1.4\n")
    xref_offsets = [0]
    for i, obj in enumerate(objects, start=1):
        xref_offsets.append(len(pdf))
        pdf.extend(f"{i} 0 obj\n".encode("ascii"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objects)+1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in xref_offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))

    pdf.extend(
        f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
            "ascii"
        )
    )

    path.write_bytes(pdf)
