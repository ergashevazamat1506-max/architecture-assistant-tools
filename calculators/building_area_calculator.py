
def calculate_room_area(length, width):
    if length <= 0 or width <= 0:
        raise ValueError("O'lchamlar musbat bo'lishi kerak")
    return length * width


def main():
    print("BUILDING AREA CALCULATOR")
    rooms = []

    count = int(input("Xonalar soni: "))

    if count <= 0:
        print("Xonalar soni 0 dan katta bo'lishi kerak.")
        return

    for i in range(count):
        print(f"\n{i + 1}-xona")
        name = input("Xona nomi: ")
        length = float(input("Uzunligi (m): "))
        width = float(input("Eni (m): "))

        area = calculate_room_area(length, width)
        rooms.append((name, area))

    print("\n===== HISOBOT =====")
    total = 0

    for name, area in rooms:
        print(f"{name}: {area:.2f} m2")
        total += area

    print("-------------------")
    print(f"Umumiy maydon: {total:.2f} m2")


if __name__ == "__main__":
    main()
