
import os
import ezdxf
from ezdxf.path import make_path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from datetime import date


def polygon_area(points):
    """Polygon yuzasini hisoblash."""
    area = 0
    n = len(points)

    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        area += x1 * y2 - x2 * y1

    return abs(area) / 2


def point_inside(point, polygon):
    """Nuqta polygon ichida joylashganini tekshirish."""
    x, y = point
    inside = False

    for i in range(len(polygon)):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % len(polygon)]

        if (y1 > y) != (y2 > y):
            cross_x = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < cross_x:
                inside = not inside

    return inside


def get_closed_polylines(block):
    """Yopiq POLYLINE va LWPOLYLINE larni topish."""
    result = []

    for entity in block:
        kind = entity.dxftype()

        if kind == "LWPOLYLINE":
            if not entity.closed:
                continue

        elif kind == "POLYLINE":
            if not entity.is_closed:
                continue

        else:
            continue

        # Egri segmentlarni ham hisobga olish
        path = make_path(entity)
        vertices = list(path.flattening(distance=0.5))

        points = [(p.x, p.y) for p in vertices]

        if len(points) > 1 and points[0] == points[-1]:
            points.pop()

        if len(points) < 3:
            continue

        area = polygon_area(points)

        if area <= 0:
            continue

        result.append({
            "handle": entity.dxf.handle,
            "layer": entity.dxf.layer,
            "points": points,
            "area_mm2": area
        })

    return result


def classify_contours(polygons):
    """Ichki va tashqi konturlarni aniqlash."""

    for poly in polygons:
        point = poly["points"][0]
        depth = 0

        for other in polygons:
            if other is poly:
                continue

            if other["area_mm2"] > poly["area_mm2"]:
                if point_inside(point, other["points"]):
                    depth += 1

        poly["depth"] = depth

        if depth == 0:
            poly["type"] = "Umumiy kontur"
        elif depth == 1:
            poly["type"] = "Tashqi kontur"
        elif depth == 2:
            poly["type"] = "Ichki kontur"
        else:
            poly["type"] = "Boshqa kontur"

        poly["area_m2"] = poly["area_mm2"] / 1000000

    return polygons


def create_excel(polygons, filename):
    wb = Workbook()
    ws = wb.active
    ws.title = "DXF Hisobot"

    ws.append([
        "T/r", "Kontur turi", "ID",
        "Qatlam", "Maydon (mm2)", "Maydon (m2)"
    ])

    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            "solid", fgColor="305496"
        )
        cell.alignment = Alignment(horizontal="center")

    for i, p in enumerate(polygons, 1):
        ws.append([
            i,
            p["type"],
            p["handle"],
            p["layer"],
            round(p["area_mm2"], 2),
            round(p["area_m2"], 3)
        ])

    outer_total = sum(
        p["area_m2"] for p in polygons
        if p["depth"] == 1
    )

    inner_total = sum(
        p["area_m2"] for p in polygons
        if p["depth"] == 2
    )

    ws.append([])
    ws.append(["Tashqi konturlar jami", "", "", "", "", outer_total])
    ws.append(["Ichki konturlar jami", "", "", "", "", inner_total])

    for column in ws.columns:
        letter = column[0].column_letter
        ws.column_dimensions[letter].width = 23

    wb.save(filename)


def create_pdf(polygons, filename):
    pdf = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(
        "DXF ARCHITECTURE AREA REPORT",
        styles["Title"]
    ))

    elements.append(Spacer(1, 8 * mm))

    elements.append(Paragraph(
        f"Report date: {date.today()}",
        styles["Normal"]
    ))

    data = [[
        "No", "Contour type", "ID",
        "Area mm2", "Area m2"
    ]]

    for i, p in enumerate(polygons, 1):
        data.append([
            str(i),
            p["type"],
            p["handle"],
            f'{p["area_mm2"]:.0f}',
            f'{p["area_m2"]:.3f}'
        ])

    outer_total = sum(
        p["area_m2"] for p in polygons
        if p["depth"] == 1
    )

    inner_total = sum(
        p["area_m2"] for p in polygons
        if p["depth"] == 2
    )

    data.append(["", "Tashqi jami", "", "", f"{outer_total:.3f}"])
    data.append(["", "Ichki jami", "", "", f"{inner_total:.3f}"])

    table = Table(
        data,
        colWidths=[12*mm, 43*mm, 25*mm, 40*mm, 35*mm]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#305496")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(Spacer(1, 8 * mm))
    elements.append(table)

    pdf.build(elements)


def main():
    print("DXF ARCHITECTURE AREA CALCULATOR")
    print("--------------------------------")

    filename = input(
        "DXF fayl nomi [Namuna_ish_2.dxf.dxf]: "
    ).strip()

    if not filename:
        filename = "Namuna_ish_2.dxf.dxf"

    if not os.path.isfile(filename):
        print("Xatolik: DXF fayl topilmadi!")
        return

    try:
        doc = ezdxf.readfile(filename)
    except Exception as error:
        print(f"DXF o'qishda xatolik: {error}")
        return

    units = doc.header.get("$INSUNITS", 0)

    if units != 4:
        print("OGOHLANTIRISH: DXF birligi mm sifatida belgilanmagan.")
        print("Hisoblash mm deb qabul qilinadi. Birlikni tekshiring.")

    print("\nYopiq konturlar mavjud bloklar:")

    candidates = []

    for block in doc.blocks:
        if block.name.startswith("*"):
            continue

        count = len(get_closed_polylines(block))

        if count >= 2:
            candidates.append((block.name, count))
            print(f"{block.name}: {count} ta")

    block_name = input(
        "\nBlok nomini kiriting [sfwefw]: "
    ).strip()

    if not block_name:
        block_name = "sfwefw"

    try:
        block = doc.blocks[block_name]
    except Exception:
        print("Xatolik: bunday blok topilmadi!")
        return

    polygons = get_closed_polylines(block)

    if not polygons:
        print("Yopiq konturlar topilmadi!")
        return

    polygons = classify_contours(polygons)

    print("\n====== DXF HISOBOT ======")

    for p in polygons:
        print(
            f'{p["type"]}: '
            f'{p["area_m2"]:.3f} m2 '
            f'(ID: {p["handle"]})'
        )

    outer_total = sum(
        p["area_m2"] for p in polygons
        if p["depth"] == 1
    )

    inner_total = sum(
        p["area_m2"] for p in polygons
        if p["depth"] == 2
    )

    print("\nTashqi konturlar jami:", round(outer_total, 3), "m2")
    print("Ichki konturlar jami:", round(inner_total, 3), "m2")

    create_excel(polygons, "DXF_Area_Report.xlsx")
    create_pdf(polygons, "DXF_Area_Report.pdf")

    print("\nExcel va PDF hisobotlar yaratildi!")


if __name__ == "__main__":
    main()
