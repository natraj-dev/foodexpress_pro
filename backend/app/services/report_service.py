
from __future__ import annotations

import csv
import os
import uuid
from typing import Sequence

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

REPORTS_DIR = os.path.join(os.path.dirname(
    os.path.dirname(__file__)), "static", "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)


def _new_filename(report_type: str, ext: str) -> str:
    return os.path.join(REPORTS_DIR, f"{report_type.lower()}_{uuid.uuid4().hex[:10]}.{ext}")


def export_csv(report_type: str, headers: Sequence[str], rows: Sequence[Sequence]) -> str:
    path = _new_filename(report_type, "csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    return path


def export_excel(report_type: str, headers: Sequence[str], rows: Sequence[Sequence], title: str = "Report") -> str:
    path = _new_filename(report_type, "xlsx")
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31] or "Report"

    header_fill = PatternFill(start_color="FF6B00",
                              end_color="FF6B00", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    ws.append(list(headers))
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font

    for row in rows:
        ws.append(list(row))

    for col_cells in ws.columns:
        length = max((len(str(c.value)) if c.value is not None else 0)
                     for c in col_cells)
        ws.column_dimensions[col_cells[0].column_letter].width = min(
            max(length + 2, 10), 40)

    wb.save(path)
    return path


def export_pdf(report_type: str, headers: Sequence[str], rows: Sequence[Sequence], title: str = "Report") -> str:
    path = _new_filename(report_type, "pdf")
    doc = SimpleDocTemplate(path, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    elements = [
        Paragraph(f"FoodExpress Pro - {title}", styles["Title"]), Spacer(1, 12)]

    table_data = [list(headers)] + [[str(v) for v in row] for row in rows]
    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FF6B00")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#FFF3E8")]),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)
    return path


def export_report(report_format: str, report_type: str, headers: Sequence[str], rows: Sequence[Sequence], title: str) -> str:
    if report_format == "CSV":
        return export_csv(report_type, headers, rows)
    if report_format == "EXCEL":
        return export_excel(report_type, headers, rows, title)
    if report_format == "PDF":
        return export_pdf(report_type, headers, rows, title)
    raise ValueError(f"Unsupported report format: {report_format}")
