"""Generate a Teamcenter-style specification PDF padded to a precise target size.

Usage:
    python script.py                       # defaults to 150 MB
    python script.py my_test.pdf 500       # custom name and size
"""

import os
import sys

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# Padding is written to disk in chunks of this size to keep memory flat.
CHUNK = 8 * 1024 * 1024


def _build_base_document(filepath, target_size_mb):
    """Render the readable part of the PDF: title block, metadata, BOM table."""
    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        title="PLM Custom Stress Test Document",
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Heading1"],
        fontSize=22,
        textColor=colors.HexColor("#005A9C"),
        spaceAfter=15,
    )
    meta_style = ParagraphStyle(
        "MetaStyle",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
    )

    metadata = (
        "<b>Document ID:</b> TC-CUSTOM-STRESS-GENERATOR<br/>"
        "<b>Target Dynamic Size:</b> {} MB<br/>"
        "<b>Status:</b> Production Simulation / Active Verification<br/>"
        "<b>Classification:</b> Confidential - Internal Parser Test"
    ).format(target_size_mb)

    story = [
        Paragraph("<b>Siemens Teamcenter Lifecycle Validation Document</b>", title_style),
        Spacer(1, 10),
        Paragraph(metadata, meta_style),
        Spacer(1, 20),
        Paragraph("<b>Sample Bill of Materials (BOM) Hierarchy Extract</b>", styles["Heading3"]),
        Spacer(1, 8),
    ]

    bom_data = [
        ["Line Item", "Part Number", "Revision", "Description", "Qty", "UOM"],
        ["1", "PRT-009231-A", "01", "Testing TC Attachment Section", "1", "PC"],
        ["2", "ASY-001422-B", "03", "12345678 TC Check Document", "1", "PC"],
        ["3", "WR-000843-0", "12", "white brown blue black yellow greeen", "4", "PC"],
    ]

    table = Table(bom_data, colWidths=[60, 90, 50, 200, 40, 40])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#005A9C")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F5F7FA")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D3D3D3")),
            ]
        )
    )
    story.append(table)
    doc.build(story)


def _wrapper_parts(payload_len):
    """Return the bytes that bracket the padding payload."""
    header = (
        b"\n999 0 obj\n<< /Length %d /Type /Metadata /Subtype /XML >>\nstream\n"
        % payload_len
    )
    footer = b"\nendstream\nendobj\n"
    return header, footer


def _solve_payload_length(budget):
    """Find the payload size that makes payload + wrapper land exactly on budget.

    The /Length value's own digit count depends on the payload size, so this
    converges rather than solving in one step.
    """
    payload_len = budget
    for _ in range(8):
        header, footer = _wrapper_parts(payload_len)
        overhead = len(header) + len(footer)
        candidate = budget - overhead
        if candidate == payload_len:
            return payload_len
        payload_len = candidate
    return payload_len


def generate_custom_plm_pdf(filename, target_size_mb):
    filepath = os.path.abspath(filename)
    _build_base_document(filepath, target_size_mb)

    target_bytes = int(target_size_mb * 1024 * 1024)
    base_size = os.path.getsize(filepath)

    if base_size >= target_bytes:
        print(
            "Base document is already {:.2f} MB, at or above the {} MB target. "
            "Nothing padded.".format(base_size / (1024 * 1024), target_size_mb)
        )
        return filepath

    with open(filepath, "rb") as handle:
        pdf_content = handle.read()

    marker = b"%%EOF"
    if marker not in pdf_content:
        raise ValueError("No %%EOF marker found; the base PDF looks malformed.")

    head, tail = pdf_content.rsplit(marker, 1)

    budget = target_bytes - base_size
    payload_len = _solve_payload_length(budget)
    if payload_len <= 0:
        print(
            "Target of {} MB leaves no room for a padding object "
            "(base document is {} bytes). Nothing padded.".format(target_size_mb, base_size)
        )
        return filepath

    header, footer = _wrapper_parts(payload_len)

    with open(filepath, "wb") as handle:
        handle.write(head)
        handle.write(header)
        remaining = payload_len
        block = b"X" * min(CHUNK, remaining)
        while remaining > 0:
            span = min(CHUNK, remaining)
            handle.write(block[:span])
            remaining -= span
        handle.write(footer)
        handle.write(marker)
        handle.write(tail)

    final_size = os.path.getsize(filepath)
    print(
        "Successfully generated: {} ({:.2f} MB, {} bytes)".format(
            os.path.basename(filepath), final_size / (1024 * 1024), final_size
        )
    )
    return filepath


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "tc_stress_test_250mb.pdf"
    size = float(sys.argv[2]) if len(sys.argv) > 2 else 250
    generate_custom_plm_pdf(name, size)