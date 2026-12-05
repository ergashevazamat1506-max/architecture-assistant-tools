def calculate_area(length, width):
    if length <= 0 or width <= 0:
        raise ValueError("O'lchamlar musbat bo'lishi kerak")
    return length * width


def main():
    print("ARCHITECTURE AREA CALCULATOR")
    length = float(input("Uzunlik (m): "))
    width = float(input("Eni (m): "))

    area = calculate_area(length, width)
    print(f"Xona maydoni: {area:.2f} m2")


if __name__ == "__main__":
    main()
