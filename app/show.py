import time, sys, os
from .ui import print_center_block, style_line, style_hint, show_cursor, wrap_to_lines

def _key_pressed():
    # Esc/Q/Ctrl+C
    try:
        if os.name == "nt":
            import msvcrt
            if msvcrt.kbhit():
                ch = msvcrt.getch()
                if ch in (b'\x1b', b'q', b'Q'): return True
        else:
            import select, termios, tty
            if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
                ch = sys.stdin.read(1)
                if ch in ('\x1b', 'q', 'Q'): return True
    except Exception:
        pass
    return False

def run_show(events, t0, drift_guard=0.04, pre_roll=0.0, margin_cols=4, max_lines=2, on_stop=None):
    if pre_roll and events and events[0].t >= pre_roll:
        print_center_block([style_hint("…")])
        while time.perf_counter() - t0 < pre_roll:
            if _key_pressed():
                if on_stop: on_stop()
                show_cursor(); return
            time.sleep(0.01)

    last = None
    for ev in events:
        while True:
            if _key_pressed():
                if on_stop: on_stop()
                print_center_block([style_hint("■")])
                show_cursor()
                return
            dt = time.perf_counter() - t0
            w = ev.t - dt
            if w <= -drift_guard or w <= 0: break
            time.sleep(min(0.02, w))
        if ev.text != last:
            lines = [style_line(x) for x in wrap_to_lines(ev.text, margin_cols, max_lines)]
            print_center_block(lines)
            last = ev.text

    print_center_block([style_hint("■")])
    show_cursor()
