
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


def main():
    print("ARCHITECTURE EXCEL REPORT")
    print("========================")

    rooms = []
    total_area = 0

    room_count = int(input("Xonalar soni: "))

    for i in range(room_count):
        print(f"\n{i + 1}-xona")

        name = input("Xona nomi: ")
        length = float(input("Uzunligi (m): "))
        width = float(input("Eni (m): "))

        if length <= 0 or width <= 0:
            print("Xato: o'lchamlar musbat bo'lishi kerak.")
            return

        area = length * width
        rooms.append([name, length, width, area])
        total_area += area

    wb = Workbook()
    ws = wb.active
    ws.title = "Area Report"

    ws.append(["Xona nomi", "Uzunlik (m)", "Eni (m)", "Maydon (m2)"])

    for room in rooms:
        ws.append(room)

    ws.append(["JAMI", "", "", total_area])

    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="305496")
        cell.alignment = Alignment(horizontal="center")

    for cell in ws[ws.max_row]:
        cell.font = Font(bold=True)

    for column in ws.columns:
        ws.column_dimensions[column[0].column_letter].width = 18

    for row in ws.iter_rows(min_row=2, min_col=2, max_col=4):
        for cell in row:
            cell.number_format = "0.00"

    wb.save("Architecture_Area_Report.xlsx")

    print("\nExcel hisobot yaratildi!")
    print(f"Umumiy maydon: {total_area:.2f} m2")
    print("Fayl: Architecture_Area_Report.xlsx")


if __name__ == "__main__":
    main()
