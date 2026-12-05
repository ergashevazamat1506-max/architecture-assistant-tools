
def main():
    print("BUILDING AREA CALCULATOR")
    print("========================")

    rooms = []
    total_area = 0

    room_count = int(input("Xonalar sonini kiriting: "))

    for i in range(room_count):
        print(f"\n{i + 1}-xona")

        name = input("Xona nomi: ")
        length = float(input("Uzunligi (m): "))
        width = float(input("Eni (m): "))

        if length <= 0 or width <= 0:
            print("Xato: o'lchamlar musbat bo'lishi kerak.")
            return

        area = length * width
        rooms.append((name, area))
        total_area += area

    print("\n===== HISOBOT =====")

    for name, area in rooms:
        print(f"{name}: {area:.2f} m2")

    print("-------------------")
    print(f"Umumiy maydon: {total_area:.2f} m2")


if __name__ == "__main__":
    main()
