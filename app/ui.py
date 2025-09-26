import os, sys, shutil, re, textwrap

CSI = "\x1b["

def term_size():
    sz = shutil.get_terminal_size(fallback=(80,24))
    return sz.columns, sz.lines

def clear():
    os.system("cls" if os.name=="nt" else "clear")

def strip_ansi(s: str):
    return re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", s)

def _center_line(line: str, cols: int):
    pad = max(0, (cols - len(strip_ansi(line))) // 2)
    return " " * pad + line[:cols]

def print_center_block(lines, top=None):
    cols, rows = term_size()
    if top is None:
        top = max(1, (rows // 2) - (len(lines) // 2))
    sys.stdout.write(CSI + "?25l")
    sys.stdout.write(CSI + "2J")
    sys.stdout.write(CSI + "H")
    for i, ln in enumerate(lines):
        sys.stdout.write(CSI + f"{top+i};1H")
        sys.stdout.write(_center_line(ln.strip(), cols) + "\n")
    sys.stdout.flush()

def style_line(s: str): return f"\x1b[1m\x1b[97m{s}\x1b[0m"
def style_hint(s: str): return f"\x1b[90m{s}\x1b[0m"
def show_cursor(): sys.stdout.write(CSI+"?25h"); sys.stdout.flush()

def wrap_to_lines(text: str, margin_cols: int, max_lines: int):
    cols, _ = term_size()
    width = max(10, cols - 2*margin_cols)
    wrapped = textwrap.wrap(text.strip(), width=width, break_long_words=True, break_on_hyphens=True)
    if len(wrapped) <= max_lines:
        return wrapped
    # ужимаем в две строки: первая как есть, вторую — остаток
    first = wrapped[0]
    rest = " ".join(wrapped[1:])
    cols, _ = term_size()
    width2 = max(10, cols - 2*margin_cols)
    rest_lines = textwrap.wrap(rest, width=width2, break_long_words=True, break_on_hyphens=True)
    second = rest_lines[0] if rest_lines else ""
    return [first, second]
