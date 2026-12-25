# The main code for the Calculator 
def add(a: float, b: float) -> float:
    return a + b


def sub(a: float, b: float) -> float:
    return a - b


def mul(a: float, b: float) -> float:
    return a * b


def div(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("Denominator cannot be zero")
    return a / b


def run_cli() -> None:
    operations = {
        1: ("+", add),
        2: ("-", sub),
        3: ("*", mul),
        4: ("/", div),
    }

    print("Select Operation:\n1. Add\n2. Subtract\n3. Multiply\n4. Divide")
    try:
        sel = int(input("Enter choice (1/2/3/4): ").strip())
        if sel not in operations:
            print("Invalid input")
            return

        a = float(input("Enter first number: ").strip())
        b = float(input("Enter second number: ").strip())

        symbol, func = operations[sel]
        result = func(a, b)
        print(f"{a} {symbol} {b} = {result}")
    except ValueError:
        print("Invalid input: please enter valid numbers.")
    except ZeroDivisionError as exc:
        print(f"Error: {exc}")


if __name__ == "__main__":
    run_cli()