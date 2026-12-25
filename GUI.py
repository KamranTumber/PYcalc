import re
import tkinter as tk
import tkinter.font
import tkinter.messagebox

from main import add, div, mul, sub

OPERATIONS = {
    "+": add,
    "-": sub,
    "*": mul,
    "/": div,
}

# Matches an optional leading sign on the first operand, an operator, and the second operand.
EXPRESSION_RE = re.compile(r"^\s*([+-]?\d+(?:\.\d+)?)\s*([+\-*/])\s*([+-]?\d+(?:\.\d+)?)\s*$")

# Colours
WINDOW_BG = "#141a2b"
DISPLAY_FG = "#f4f8ff"
SKY = "#87ceeb"

# Each style is (normal, highlighted, pressed, text colour).
NUMBER = ("#232c45", "#2f3a5a", "#1b2236", "#f4f8ff")
OPERATOR = ("#2b4560", "#365776", "#223850", SKY)
CLEAR = ("#4a2f45", "#5e3c58", "#3b2537", "#ffb3c1")
EQUALS = (SKY, "#a9dff5", "#6bb6d6", "#10202e")

# Button size, corner radius and spacing, in pixels
KEY_W, KEY_H, RADIUS, GAP = 72, 60, 16, 10


def format_result(value: float) -> str:
    return str(int(value)) if value.is_integer() else str(value)


def evaluate_expression(expr: str) -> str:
    match = EXPRESSION_RE.match(expr)
    if not match:
        raise ValueError("Syntax Error")

    left_str, op, right_str = match.groups()
    a = float(left_str)
    b = float(right_str)
    result = OPERATIONS[op](a, b)
    return format_result(result)


def blend(top: str, bottom: str, amount: float) -> str:
    """Mix two #rrggbb colours. An amount of 1 gives the top colour."""
    pairs = [(int(top[i:i + 2], 16), int(bottom[i:i + 2], 16)) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(t * amount + b * (1 - amount)):02x}" for t, b in pairs)


def rounded_image(width: int, height: int, colour: str) -> tk.PhotoImage:
    """Draw a rounded rectangle with smooth corners."""
    image = tk.PhotoImage(width=width, height=height)
    image.put(colour, to=(0, 0, width, height))
    for y in range(RADIUS):
        for x in range(RADIUS):
            distance = ((RADIUS - x - 0.5) ** 2 + (RADIUS - y - 0.5) ** 2) ** 0.5
            cover = max(0.0, min(1.0, RADIUS - distance + 0.5))
            if cover < 1:
                pixel = blend(colour, WINDOW_BG, cover)
                for px in (x, width - 1 - x):
                    for py in (y, height - 1 - y):
                        image.put(pixel, to=(px, py))
    return image


def make_button(parent, text, style, font, command, columns=1) -> tk.Button:
    """Create a flat rounded button that lights up on hover and darkens when pressed."""
    # Tk adds 2 pixels around each image, so wide keys need that extra to line up.
    width = KEY_W * columns + (GAP + 2) * (columns - 1)
    normal, hover, pressed = (rounded_image(width, KEY_H, colour) for colour in style[:3])
    button = tk.Button(
        parent, text=text, image=normal, compound="center", font=font, command=command,
        fg=style[3], activeforeground=style[3], bg=WINDOW_BG, activebackground=WINDOW_BG,
        relief="flat", overrelief="flat", bd=0, highlightthickness=0, padx=0, pady=0,
        cursor="hand2",
    )
    button.images = (normal, hover, pressed)  # keep a reference so they are not deleted
    for event, image in (
        ("<Enter>", hover), ("<Leave>", normal), ("<FocusIn>", hover), ("<FocusOut>", normal),
        ("<ButtonPress-1>", pressed),
    ):
        button.bind(event, lambda _event, img=image: button.config(image=img))

    def release(event) -> None:
        inside = 0 <= event.x < width and 0 <= event.y < KEY_H
        button.config(image=hover if inside else normal)

    button.bind("<ButtonRelease-1>", release)
    return button


def main() -> None:
    win = tk.Tk()
    win.title("Calculator")
    win.configure(bg=WINDOW_BG)
    win.resizable(False, False)

    family = tkinter.font.nametofont("TkDefaultFont").actual("family")
    display_font = tkinter.font.Font(family=family, size=-38)
    key_font = (family, -22)
    operator_font = (family, -28)

    frame = tk.Frame(win, bg=WINDOW_BG, padx=16, pady=16)
    frame.pack()

    # A fixed-height row stops the buttons moving when the text size changes.
    frame.rowconfigure(0, minsize=78)
    text_var = tk.StringVar()
    entry = tk.Entry(
        frame, textvariable=text_var, font=display_font, justify="right", width=1, bd=0, relief="flat",
        bg=WINDOW_BG, fg=DISPLAY_FG, insertbackground=SKY, highlightthickness=0,
        selectbackground=SKY, selectforeground=EQUALS[3],
    )
    entry.grid(row=0, column=0, columnspan=4, sticky="ew", padx=GAP)
    tk.Frame(frame, bg=SKY, height=2).grid(
        row=1, column=0, columnspan=4, sticky="ew", padx=GAP // 2, pady=(0, 14)
    )

    def fit_text(*_args) -> None:
        """Shrink the text so long sums and answers stay fully visible."""
        room = entry.winfo_width() - 8
        for size in range(38, 13, -2):
            display_font.configure(size=-size)
            if display_font.measure(text_var.get()) <= room:
                break

    text_var.trace_add("write", fit_text)

    def show_end() -> None:
        entry.icursor(tk.END)
        entry.xview_moveto(1)

    def click(num: str) -> None:
        entry.insert(tk.END, num)
        show_end()

    def point() -> None:
        """Add a decimal point, but only one per number."""
        current = re.split(r"[+*/-]", entry.get())[-1].strip()
        if "." not in current:
            click("." if current else "0.")

    def equal(_event=None) -> None:
        try:
            res = evaluate_expression(entry.get())
            entry.delete(0, tk.END)
            entry.insert(0, res)
            show_end()
        except ZeroDivisionError as exc:
            tkinter.messagebox.showerror("Error", str(exc))
        except ValueError:
            tkinter.messagebox.showinfo("Error", "Syntax Error")

    def clear() -> None:
        entry.delete(0, tk.END)

    # (label, style, command, row, column, columns wide)
    buttons = [
        ("Clear", CLEAR, clear, 2, 0, 3),
        ("0", NUMBER, lambda: click("0"), 6, 0, 2),
        (".", NUMBER, point, 6, 2, 1),
        ("=", EQUALS, equal, 6, 3, 1),
    ]
    for i, digit in enumerate("789456123"):
        buttons.append((digit, NUMBER, lambda d=digit: click(d), 3 + i // 3, i % 3, 1))
    for row, (label, op) in enumerate((("÷", "/"), ("×", "*"), ("−", "-"), ("+", "+")), start=2):
        buttons.append((label, OPERATOR, lambda o=op: click(o), row, 3, 1))

    for text, style, command, row, column, columns in sorted(buttons, key=lambda b: b[3:5]):
        font = operator_font if style in (OPERATOR, EQUALS) else key_font
        make_button(frame, text, style, font, command, columns).grid(
            row=row, column=column, columnspan=columns, padx=GAP // 2, pady=GAP // 2
        )

    win.bind("<Return>", equal)
    win.bind("<KP_Enter>", equal)
    entry.focus_set()
    win.mainloop()


if __name__ == "__main__":
    main()
