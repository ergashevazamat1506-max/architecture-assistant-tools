
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import date


def main():
    print("PDF ARCHITECTURE REPORT")
    rooms = []
    total_area = 0

    room_count = int(input("Xonalar soni: "))

    for i in range(room_count):
        print(f"\n{i + 1}-xona")
        name = input("Xona nomi: ")
        length = float(input("Uzunligi (m): "))
        width = float(input("Eni (m): "))

        if length <= 0 or width <= 0:
            print("O'lchamlar musbat bo'lishi kerak.")
            return

        area = length * width
        rooms.append([name, length, width, area])
        total_area += area

    pdf = SimpleDocTemplate(
        "Architecture_Area_Report.pdf",
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(
        "ARCHITECTURAL AREA REPORT",
        styles["Title"]
    ))
    elements.append(Spacer(1, 10 * mm))

    elements.append(Paragraph(
        f"Report date: {date.today()}",
        styles["Normal"]
    ))
    elements.append(Spacer(1, 8 * mm))

    data = [
        ["Room", "Length (m)", "Width (m)", "Area (m2)"]
    ]

    for room in rooms:
        data.append([
            room[0],
            f"{room[1]:.2f}",
            f"{room[2]:.2f}",
            f"{room[3]:.2f}"
        ])

    data.append(["TOTAL", "", "", f"{total_area:.2f}"])

    table = Table(
        data,
        colWidths=[65 * mm, 30 * mm, 30 * mm, 35 * mm]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#305496")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#D9EAF7")),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 10 * mm))
    elements.append(Paragraph(
        f"Total building area: {total_area:.2f} m2",
        styles["Heading2"]
    ))

    pdf.build(elements)

    print("\nPDF hisobot yaratildi!")
    print(f"Umumiy maydon: {total_area:.2f} m2")
    print("File: Architecture_Area_Report.pdf")


if __name__ == "__main__":
    main()
