import time
import pygame

class Player:
    def __init__(self): pass
    def load(self, path: str):
        pygame.mixer.init()
        pygame.mixer.music.load(path)
    def play(self):
        t0 = time.perf_counter()
        pygame.mixer.music.play()
        return t0
    def is_playing(self):
        return pygame.mixer.music.get_busy()
    def wait(self):
        while self.is_playing():
            time.sleep(0.05)
    def stop(self):
        try: pygame.mixer.music.stop()
        except Exception: pass
