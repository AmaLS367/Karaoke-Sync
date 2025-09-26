import time, sys, pygame
from .ui_window import init_window, build_text_block, render_block

def _ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3

def _ease_out_quart(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 4

def _idle_effect_bars(screen, *, bg, fg=(255,255,255), margin_px=80, speed=1.0):
    clock = pygame.time.Clock()
    W, H = screen.get_size()
    left = margin_px; right = W - margin_px; top = margin_px; bottom = H - margin_px
    n = max(8, min(24, (right - left) // 60))  # количество столбцов
    bw = (right - left) // (n * 2)            # ширина столбца
    phis = [i * 0.6 for i in range(n)]        # фазы
    t0 = time.perf_counter()
    def frame():
        t = (time.perf_counter() - t0) * speed
        screen.fill(bg)
        cx = (left + right) // 2
        for i in range(n):
            x = left + i * 2 * bw + bw // 2
            # псевдосинус высоты
            import math
            h_norm = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 3.2 + phis[i]))
            h = int((bottom - top) * 0.35 * h_norm)
            rect = pygame.Rect(x - bw//2, (top + bottom)//2 - h//2, bw, h)
            pygame.draw.rect(screen, fg, rect, border_radius=6)
        pygame.display.flip()
        clock.tick(60)
    return frame


def _animate_transition(screen, prev_blk, next_blk, *, bg, in_ms, out_ms, idle_ms):
    clock = pygame.time.Clock()
    start = time.perf_counter()

    while True:
        t = (time.perf_counter() - start) * 1000.0
        screen.fill(bg)

        # prev: fade + лёгкий shrink + лёгкий подъём
        if prev_blk is not None:
            q = 1.0 if out_ms <= 0 else min(1.0, t / out_ms)
            q = max(0.0, min(1.0, q))
            alpha_prev = int(255 * (1.0 - q))
            scale_prev = 1.0 - 0.04 * q
            dy_prev = int(-12 * q)

            surf, rect = prev_blk
            s = surf
            if scale_prev != 1.0:
                w, h = s.get_size()
                s = pygame.transform.smoothscale(s, (max(1, int(w*scale_prev)), max(1, int(h*scale_prev))))
            if alpha_prev != 255:
                s = s.copy(); s.set_alpha(alpha_prev)
            r = s.get_rect(center=(rect.centerx, rect.centery + dy_prev))
            screen.blit(s, r)

        # next: fade + лёгкий grow + мягкий подъём к центру
        if next_blk is not None:
            p = 1.0 if in_ms <= 0 else min(1.0, t / in_ms)
            p = max(0.0, min(1.0, p))
            alpha_next = int(255 * p)
            scale_next = 0.92 + 0.08 * p
            dy_next = int(14 * (1.0 - p))

            surf, rect = next_blk
            s = surf
            if scale_next != 1.0:
                w, h = s.get_size()
                s = pygame.transform.smoothscale(s, (max(1, int(w*scale_next)), max(1, int(h*scale_next))))
            if alpha_next != 255:
                s = s.copy(); s.set_alpha(alpha_next)
            r = s.get_rect(center=(rect.centerx, rect.centery + dy_next))
            screen.blit(s, r)

        pygame.display.flip()

        done_prev = (prev_blk is None) or (t >= out_ms)
        done_next = (next_blk is None) or (t >= in_ms)
        if done_prev and done_next:
            break

        for e in pygame.event.get():
            if e.type == pygame.QUIT: return "quit"
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_q): return "quit"

        clock.tick(120)

    # Без «idle»-подпрыгиваний. Возвращаем статичную конечную картинку.
    return None


def run_show_window(
    events, t0, *,
    w, h, font_path, fg, bg, shadow, shadow_offset, stroke, stroke_w,
    drift_guard=0.04, pre_roll=0.0,
    max_lines=2, margin_px=80, size_min=36, size_max=140,
    on_stop=None,
    anim_in_ms=420, anim_out_ms=300, anim_idle_ms=120,
    IDLE_HIDE=True, IDLE_GAP_MS=600, IDLE_FADE_MS=260, IDLE_EFFECT="bars", IDLE_EFFECT_SPEED=1.0
):
    screen = init_window(w, h, bg)
    clock = pygame.time.Clock()

    def build_block(text):
        return build_text_block(
            screen, font_path, text,
            fg=fg, shadow=shadow, shadow_offset=shadow_offset,
            stroke=stroke, stroke_w=stroke_w,
            max_lines=max_lines, margin_px=margin_px,
            size_min=size_min, size_max=size_max
        )

    prev_block = None
    next_block = None

    if pre_roll and events and events[0].t >= pre_roll:
        next_block = build_block("…")
        render_block(screen, next_block[0], next_block[1], bg=bg, alpha=220, scale=1.0, dy=0)
        while time.perf_counter() - t0 < pre_roll:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    if on_stop: on_stop()
                    pygame.quit(); sys.exit(0)
                if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_q):
                    if on_stop: on_stop()
                    return
            clock.tick(120)

    last = None
    i, n = 0, len(events)

    while True:
        now = time.perf_counter()
        dt = now - t0

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                if on_stop: on_stop()
                return
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_q):
                if on_stop: on_stop()
                return

        while i < n and (events[i].t - dt) <= 0:
            if events[i].text != last:
                prev_block = build_block(last) if last else None
                next_block = build_block(events[i].text)
                if _animate_transition(
                    screen, prev_block, next_block, bg=bg,
                    in_ms=anim_in_ms, out_ms=anim_out_ms, idle_ms=anim_idle_ms
                ) == "quit":
                    if on_stop: on_stop()
                    return
                last = events[i].text
            i += 1

        if i >= n:
            prev_block = build_block(last) if last else None
            next_block = build_block("■")
            _animate_transition(
                screen, prev_block, next_block, bg=bg,
                in_ms=anim_in_ms, out_ms=anim_out_ms, idle_ms=0
            )
            render_block(screen, next_block[0], next_block[1], bg=bg, alpha=180, scale=1.0, dy=0)
            break

        wait = events[i].t - dt

        # длинная пауза — скрываем текст и показываем idle-эффект до момента следующей строки
        if IDLE_HIDE and last and wait*1000.0 >= IDLE_GAP_MS:
            prev_block = build_block(last)

            if _animate_transition(
                screen, prev_block, None, bg=bg,
                in_ms=0, out_ms=IDLE_FADE_MS, idle_ms=0
            ) == "quit":
                if on_stop: on_stop(); return

            # idle-эффект до наступления времени следующей строки
            fx = _idle_effect_bars(screen, bg=bg, fg=fg, margin_px=margin_px, speed=IDLE_EFFECT_SPEED) if IDLE_EFFECT == "bars" else None
            while True:
                now2 = time.perf_counter()
                dt2 = now2 - t0
                if dt2 >= events[i].t - drift_guard:
                    break
                for e in pygame.event.get():
                    if e.type == pygame.QUIT: 
                        if on_stop: on_stop(); return
                    if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_q):
                        if on_stop: on_stop(); return
                if fx: fx()
                else:
                    screen.fill(bg); pygame.display.flip()


            # появление следующей строки из «пустоты»
            next_block = build_block(events[i].text)
            if _animate_transition(
                screen, None, next_block, bg=bg,
                in_ms=anim_in_ms, out_ms=0, idle_ms=anim_idle_ms
            ) == "quit":
                if on_stop: on_stop(); return
            last = events[i].text
            i += 1
            continue

        # прежняя логика «мы опоздали — вывести сразу»
        if wait <= -drift_guard:
            prev_block = build_block(last) if last else None
            next_block = build_block(events[i].text)
            if _animate_transition(
                screen, prev_block, next_block, bg=bg,
                in_ms=anim_in_ms, out_ms=anim_out_ms, idle_ms=anim_idle_ms
            ) == "quit":
                if on_stop: on_stop()
                return
            last = events[i].text
            i += 1


        clock.tick(120)
