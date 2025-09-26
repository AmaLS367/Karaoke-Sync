import time, pygame
from .config import (
    AUDIO_PATH, LRC_PATH, DRIFT_GUARD, PRE_ROLL, MODE,
    WIDTH, HEIGHT, FONT_PATH, FG, BG_COLOR, SHADOW, SHADOW_OFFSET,
    STROKE, STROKE_W, MAX_LINES, SAFE_MARGIN_PX, FONT_SIZE_MIN, FONT_SIZE_MAX,
    ANIM_IN_MS, ANIM_OUT_MS, ANIM_IDLE_MS,
    IDLE_HIDE, IDLE_GAP_MS, IDLE_FADE_MS, IDLE_EFFECT, IDLE_EFFECT_SPEED
)

from .lrc import parse_lrc
from .audio import Player
from .show_window import run_show_window
from .ui import show_cursor  

def main():
    ev = parse_lrc(str(LRC_PATH))
    p = Player(); p.load(str(AUDIO_PATH))
    assert MODE == "window", "Включи MODE='window' в config.py"

    pygame.init()
    t0 = time.perf_counter()
    p.play()
    try:
        run_show_window(
            ev, t0,
            w=WIDTH, h=HEIGHT, font_path=FONT_PATH,
            fg=FG, bg=BG_COLOR, shadow=SHADOW, shadow_offset=SHADOW_OFFSET,
            stroke=STROKE, stroke_w=STROKE_W,
            drift_guard=DRIFT_GUARD, pre_roll=PRE_ROLL,
            max_lines=MAX_LINES, margin_px=SAFE_MARGIN_PX,
            size_min=FONT_SIZE_MIN, size_max=FONT_SIZE_MAX,
            anim_in_ms=ANIM_IN_MS, anim_out_ms=ANIM_OUT_MS, anim_idle_ms=ANIM_IDLE_MS,
            IDLE_HIDE=IDLE_HIDE, IDLE_GAP_MS=IDLE_GAP_MS, IDLE_FADE_MS=IDLE_FADE_MS,
            IDLE_EFFECT=IDLE_EFFECT, IDLE_EFFECT_SPEED=IDLE_EFFECT_SPEED,
            on_stop=p.stop
        )
    except KeyboardInterrupt:
        p.stop()
    finally:
        p.wait()
        pygame.quit()
        show_cursor()

if __name__ == "__main__":
    main()
