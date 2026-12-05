
def calculate_area(length, width):
    if length <= 0 or width <= 0:
        raise ValueError("O'lchamlar noldan katta bo'lishi kerak")

    return length * width


def main():
    print("ARCHITECTURE AREA CALCULATOR")
    print("----------------------------")

    try:
        length = float(input("Xona uzunligi (metr): "))
        width = float(input("Xona eni (metr): "))

        area = calculate_area(length, width)

        print(f"Xona maydoni: {area:.2f} m2")

    except ValueError as error:
        print(f"Xatolik: {error}")


if __name__ == "__main__":
    main()
