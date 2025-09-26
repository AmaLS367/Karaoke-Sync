import pygame, textwrap

def init_window(w, h, bg):
    pygame.display.set_caption("karaoke")
    screen = pygame.display.set_mode((w, h))
    screen.fill(bg)
    pygame.display.flip()
    return screen

def _render_with_effects(screen, font, txt, *, fg, bg, shadow, shadow_offset, stroke, stroke_w):
    w, h = screen.get_size()
    screen.fill(bg)

    # тень
    if shadow and shadow_offset != (0, 0):
        s = font.render(txt, True, shadow)
        rect = s.get_rect(center=(w//2 + shadow_offset[0], h//2 + shadow_offset[1]))
        screen.blit(s, rect)

    # обводка (простая, без контуров TrueType)
    if stroke and stroke_w > 0:
        for dx in range(-stroke_w, stroke_w+1):
            for dy in range(-stroke_w, stroke_w+1):
                if dx == 0 and dy == 0: continue
                s = font.render(txt, True, stroke)
                rect = s.get_rect(center=(w//2 + dx, h//2 + dy))
                screen.blit(s, rect)

    main = font.render(txt, True, fg)
    rect = main.get_rect(center=(w//2, h//2))
    screen.blit(main, rect)

def layout_and_render(screen, base_font_path, text, *, fg, bg, shadow, shadow_offset, stroke, stroke_w,
                      max_lines: int, margin_px: int, size_min: int, size_max: int):
    """Авто-подбор кегля и перенос в 1–2 строки так, чтобы влезло в safe area."""
    W, H = screen.get_size()
    max_w = max(100, W - margin_px*2)
    max_h = max(100, H - margin_px*2)

    # Найдём перенос по словам (максимум max_lines строк)
    def wrap_for(font):
        # приблизительная ширина символа ≈ 0.55 * size; но лучше мерить реальную ширину рендера
        words = text.strip().split()
        lines = []
        cur = ""
        for w in words:
            nxt = (cur + " " + w).strip()
            if cur == "":
                cur = w
                continue
            # измеряем
            s = font.render(nxt, True, (0,0,0))
            if s.get_width() <= max_w:
                cur = nxt
            else:
                lines.append(cur)
                cur = w
                if len(lines) == max_lines - 1:  # последняя строка — всё остальное
                    rest = " ".join([cur] + words[words.index(w)+1:])
                    lines.append(rest)
                    cur = ""
                    break
        if cur:
            lines.append(cur)
        return lines[:max_lines]

    # бинарный поиск размера шрифта
    lo, hi = size_min, size_max
    best = size_min
    best_lines = [text]
    while lo <= hi:
        mid = (lo + hi) // 2
        font = pygame.font.Font(str(base_font_path), mid)
        lines = wrap_for(font)
        # посчитаем общий bbox
        widths = []
        heights = []
        for ln in lines:
            surf = font.render(ln, True, (255,255,255))
            widths.append(surf.get_width())
            heights.append(surf.get_height())
        total_h = sum(heights) + int(0.18 * mid) * (len(lines)-1)  # межстрочный
        if max(widths, default=0) <= max_w and total_h <= max_h:
            best = mid
            best_lines = lines
            lo = mid + 2
        else:
            hi = mid - 2

    # финальный рендер блоком по центру
    font = pygame.font.Font(str(base_font_path), best)
    screen.fill(bg)
    total_surfs = [font.render(ln, True, fg) for ln in best_lines]
    line_h = total_surfs[0].get_height() if total_surfs else 0
    spacing = int(0.18 * best)
    block_h = len(total_surfs)*line_h + (len(total_surfs)-1)*spacing
    x_center, y_center = W//2, H//2
    y0 = y_center - block_h//2

    # эффекты рендерим для каждой строки отдельно
    for i, (ln, surf) in enumerate(zip(best_lines, total_surfs)):
        y = y0 + i*(line_h + spacing)
        # эффекты (тень/обводка) для строки
        if shadow and shadow_offset != (0, 0):
            sh = font.render(ln, True, shadow)
            screen.blit(sh, sh.get_rect(center=(x_center + shadow_offset[0], y + line_h//2 + shadow_offset[1])))
        if stroke and stroke_w > 0:
            for dx in range(-stroke_w, stroke_w+1):
                for dy in range(-stroke_w, stroke_w+1):
                    if dx == 0 and dy == 0: continue
                    st = font.render(ln, True, stroke)
                    screen.blit(st, st.get_rect(center=(x_center + dx, y + line_h//2 + dy)))
        screen.blit(surf, surf.get_rect(center=(x_center, y + line_h//2)))

    pygame.display.flip()

def build_text_block(screen, base_font_path, text, *, fg, shadow, shadow_offset, stroke, stroke_w,
                     max_lines: int, margin_px: int, size_min: int, size_max: int):
    # используем уже существующую layout_and_render для вычисления размеров/переноса
    # но здесь рендерим в отдельную прозрачную Surface, чтобы её масштабировать/фейдить
    W, H = screen.get_size()
    max_w = max(100, W - margin_px*2)
    max_h = max(100, H - margin_px*2)

    # подберём размер и перенос через уже имеющуюся функцию
    def choose_font_size():
        lo, hi, best = size_min, size_max, size_min
        best_lines = [text]
        while lo <= hi:
            mid = (lo + hi) // 2
            font = pygame.font.Font(str(base_font_path), mid)
            words = text.strip().split()
            lines, cur, i = [], "", 0
            while i < len(words):
                w = words[i]
                cand = (cur + " " + w).strip() if cur else w
                s = font.render(cand, True, (255,255,255))
                if s.get_width() <= max_w:
                    cur = cand; i += 1
                else:
                    if cur:
                        lines.append(cur); cur = ""
                        if len(lines) == max_lines - 1:
                            rest = " ".join(words[i:])
                            lines.append(rest); break
                    else:
                        lines.append(w); i += 1
                        if len(lines) == max_lines: break
            if cur and len(lines) < max_lines: lines.append(cur)

            heights, widths = [], []
            for ln in lines:
                s = font.render(ln, True, (255,255,255))
                widths.append(s.get_width()); heights.append(s.get_height())
            spacing = int(0.18 * mid)
            total_h = sum(heights) + spacing * (len(lines)-1)

            if max(widths or [0]) <= max_w and total_h <= max_h:
                best, best_lines = mid, lines
                lo = mid + 2
            else:
                hi = mid - 2
        return best, best_lines

    size, lines = choose_font_size()
    font = pygame.font.Font(str(base_font_path), size)
    spacing = int(0.18 * size)

    line_surfs = [font.render(ln, True, fg) for ln in lines]
    line_h = line_surfs[0].get_height() if line_surfs else 0
    block_h = len(line_surfs)*line_h + (len(line_surfs)-1)*spacing
    block_w = max((s.get_width() for s in line_surfs), default=1)

    pad = max(stroke_w, abs(shadow_offset[0]), abs(shadow_offset[1]))
    surf = pygame.Surface((block_w + pad*2, block_h + pad*2), pygame.SRCALPHA)

    y = pad
    for ln in lines:
        main = font.render(ln, True, fg)
        lw = main.get_width()
        x_centered = pad + (block_w - lw) // 2

        if shadow and shadow_offset != (0, 0):
            sh = font.render(ln, True, shadow)
            surf.blit(sh, (x_centered + shadow_offset[0], y + shadow_offset[1]))

        if stroke and stroke_w > 0:
            for dx in range(-stroke_w, stroke_w + 1):
                for dy in range(-stroke_w, stroke_w + 1):
                    if dx == 0 and dy == 0:
                        continue
                    st = font.render(ln, True, stroke)
                    surf.blit(st, (x_centered + dx, y + dy))

        surf.blit(main, (x_centered, y))
        y += line_h + spacing


    rect = surf.get_rect(center=(W//2, H//2))
    return surf, rect

def render_block(screen, block_surf, block_rect, *, bg, alpha=255, scale=1.0, dy=0):
    screen.fill(bg)
    surf = block_surf
    if scale != 1.0:
        w, h = surf.get_size()
        surf = pygame.transform.smoothscale(surf, (max(1,int(w*scale)), max(1,int(h*scale))))
    if alpha != 255:
        surf = surf.copy(); surf.set_alpha(max(0, min(255, int(alpha))))
    rect = surf.get_rect(center=(block_rect.centerx, block_rect.centery + dy))
    screen.blit(surf, rect)
    pygame.display.flip()
