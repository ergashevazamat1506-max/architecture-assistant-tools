
import os
import ezdxf
from ezdxf import path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet


def polygon_area(points):
    """Hisoblash: Shoelace formulasi."""
    total = 0
    for i in range(len(points)):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % len(points)]
        total += x1 * y2 - x2 * y1
    return abs(total) / 2


def point_inside(point, polygon):
    x, y = point
    inside = False

    j = len(polygon) - 1
    for i in range(len(polygon)):
        xi, yi = polygon[i]
        xj, yj = polygon[j]

        if (yi > y) != (yj > y):
            cross = (xj - xi) * (y - yi) / (yj - yi) + xi
            if x < cross:
                inside = not inside

        j = i

    return inside


def is_closed(entity):
    if entity.dxftype() == "LWPOLYLINE":
        return bool(entity.closed)

    return bool(entity.is_closed)


def get_polygon(entity):
    try:
        drawing_path = path.make_path(entity)
        vertices = list(drawing_path.flattening(distance=0.5))
        return [(p.x, p.y) for p in vertices]
    except Exception:
        return []


def analyze_dxf(filename):
    doc = ezdxf.readfile(filename)
    msp = doc.modelspace()

    contours = []

    for entity in msp:
        if entity.dxftype() not in ("LWPOLYLINE", "POLYLINE"):
            continue

        if not is_closed(entity):
            continue

        points = get_polygon(entity)

        if len(points) < 3:
            continue

        area = polygon_area(points)

        if area <= 1:
            continue

        contours.append({
            "id": entity.dxf.handle,
            "layer": entity.dxf.layer,
            "points": points,
            "area": area / 1_000_000
        })

    # Konturlarni ichki va tashqi turga ajratish
    for contour in contours:
        depth = 0
        test_point = contour["points"][0]

        for other in contours:
            if other["id"] == contour["id"]:
                continue

            if other["area"] > contour["area"]:
                if point_inside(test_point, other["points"]):
                    depth += 1

        contour["type"] = (
            "Tashqi" if depth % 2 == 0 else "Ichki"
        )

    return contours


def create_excel(contours, output):
    wb = Workbook()
    ws = wb.active
    ws.title = "DXF Area Report"

    ws.append([
        "ID", "Kontur turi", "Layer", "Maydon (m2)"
    ])

    for c in contours:
        ws.append([
            c["id"], c["type"], c["layer"], c["area"]
        ])

    outer = sum(c["area"] for c in contours
                if c["type"] == "Tashqi")
    inner = sum(c["area"] for c in contours
                if c["type"] == "Ichki")

    ws.append([])
    ws.append(["", "", "Tashqi konturlar jami", outer])
    ws.append(["", "", "Ichki konturlar jami", inner])
    ws.append(["", "", "Sof umumiy maydon", outer - inner])

    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            "solid", fgColor="244A73"
        )
        cell.alignment = Alignment(horizontal="center")

    for col in ws.columns:
        letter = col[0].column_letter
        ws.column_dimensions[letter].width = 23

    for row in ws.iter_rows(min_row=2, min_col=4, max_col=4):
        for cell in row:
            cell.number_format = "0.000"

    wb.save(output)


def create_pdf(contours, output):
    outer = sum(c["area"] for c in contours
                if c["type"] == "Tashqi")
    inner = sum(c["area"] for c in contours
                if c["type"] == "Ichki")

    doc = SimpleDocTemplate(
        output,
        pagesize=landscape(A4)
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(
        "DXF ARCHITECTURE AREA REPORT",
        styles["Title"]
    ))
    elements.append(Spacer(1, 15))

    data = [[
        "ID", "Kontur turi", "Layer", "Maydon (m2)"
    ]]

    for c in contours:
        data.append([
            c["id"], c["type"], c["layer"],
            f'{c["area"]:.3f}'
        ])

    data.extend([
        ["", "", "Tashqi konturlar jami", f"{outer:.3f}"],
        ["", "", "Ichki konturlar jami", f"{inner:.3f}"],
        ["", "", "Sof umumiy maydon", f"{outer-inner:.3f}"]
    ])

    table = Table(data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#244A73")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
    ]))

    elements.append(table)
    doc.build(elements)


def main():
    print("DXF ARCHITECTURE AREA CALCULATOR")
    print("=" * 40)

    filename = input("DXF fayl manzilini kiriting: ").strip()
    filename = filename.strip('"')

    if not os.path.isfile(filename):
        print("Xatolik: DXF fayl topilmadi!")
        return

    try:
        contours = analyze_dxf(filename)

        if not contours:
            print("Yopiq POLYLINE konturlar topilmadi!")
            return

        outer = sum(c["area"] for c in contours
                    if c["type"] == "Tashqi")
        inner = sum(c["area"] for c in contours
                    if c["type"] == "Ichki")

        print("\n===== DXF HISOBOT =====")

        for c in contours:
            print(
                f'{c["type"]} kontur: '
                f'{c["area"]:.3f} m2 '
                f'(ID: {c["id"]})'
            )

        print(f"\nTashqi konturlar jami: {outer:.3f} m2")
        print(f"Ichki konturlar jami: {inner:.3f} m2")
        print(f"Sof umumiy maydon: {outer-inner:.3f} m2")

        folder = os.path.dirname(os.path.abspath(filename))

        excel_file = os.path.join(
            folder, "DXF_Area_Report.xlsx"
        )
        pdf_file = os.path.join(
            folder, "DXF_Area_Report.pdf"
        )

        create_excel(contours, excel_file)
        create_pdf(contours, pdf_file)

        print("\nExcel va PDF hisobotlar yaratildi!")
        print(excel_file)
        print(pdf_file)

    except Exception as error:
        print(f"Xatolik: {error}")


if __name__ == "__main__":
    main()
