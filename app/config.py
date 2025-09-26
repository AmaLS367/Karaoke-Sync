from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"

AUDIO_PATH = ASSETS_DIR / "TheFatRat - Rise Up.mp3"
LRC_PATH   = ASSETS_DIR / "TheFatRat - Rise Up.lrc"

MODE = "window"           # "window" | "terminal" 

# Окно и текст
WIDTH, HEIGHT   = 1280, 720
SAFE_MARGIN_PX  = 80      # отступы слева/справа/сверху/снизу
MAX_LINES       = 2
FONT_PATH       = ASSETS_DIR / "fonts" / "LuckiestGuy-Regular.ttf"  # шрифт
FONT_SIZE_MIN   = 36
FONT_SIZE_MAX   = 140
FG              = (255, 255, 255)   # цвет текста
BG_COLOR        = (10, 10, 10)      # фон
SHADOW          = (0, 0, 0)         # тень
SHADOW_OFFSET   = (5, 5)
STROKE          = (0, 0, 0)         # псевдо-обводка
STROKE_W        = 2

# Анимации (мс)
ANIM_IN_MS   = 200   # появление новой строки
ANIM_OUT_MS  = 300   # исчезновение предыдущей
ANIM_IDLE_MS = 0  

DRIFT_GUARD = 0.04
PRE_ROLL    = 0.0

# Паузы
IDLE_HIDE       = True        # скрывать текст в паузах
IDLE_GAP_MS     = 10000         # пауза считается, если следующая строка дальше этого порога
IDLE_FADE_MS    = 260         # скорость исчезновения перед паузой
IDLE_EFFECT     = "bars"      # "bars" | "none"
IDLE_EFFECT_SPEED = 1.0       # множитель скорости анимации

