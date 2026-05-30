from __future__ import annotations

import sys
import time

import pygame

from assets import AssetManager

from config import (
    BG,
    FPS,
    GREEN,
    HEIGHT,
    HITS_TO_SHOW,
    POINTS_PER_HIT,
    ROUND_SECONDS,
    SCORE_FILE,
    UI_SCALE,
    WIDTH,
    AUTO_CLICKER_HITS_PER_SECOND,
)
from score_store import ScoreStore
from auto_clicker import AutoClicker

class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.mixer.init()
        pygame.display.set_caption("Kapitan Dupa")

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("arial", self.ui(30), bold=True)
        self.big_font = pygame.font.SysFont("arial", self.ui(54), bold=True)
        self.huge_font = pygame.font.SysFont("arial", self.ui(110), bold=True)

        self.assets = AssetManager()
        self.assets.load_all()

        self.score_store = ScoreStore(SCORE_FILE)

        self.state = "menu"
        self.score = 0
        self.start_time = 0.0
        self.is_pressed = False
        self.name_buffer = ""
        self.state_started_at = time.monotonic()
        self.pending_after_sound: str | None = None
        self.pending_channel: pygame.mixer.Channel | None = None
        self.auto_clicker = AutoClicker(AUTO_CLICKER_HITS_PER_SECOND)

    def ui(self, value: int | float) -> int:
        return int(value * UI_SCALE)

    def set_state(self, state: str) -> None:
        self.state = state
        self.state_started_at = time.monotonic()

    def start_intro(self) -> None:
        if self.state != "menu":
            return

        self.set_state("starting")
        self.pending_after_sound = "start_game"
        self.pending_channel = self.assets.play("rundaPierwsza")

    def start_game(self) -> None:
        self.score = 0
        self.start_time = time.monotonic()
        self.is_pressed = False
        self.name_buffer = ""
        self.auto_clicker.stop()
        self.assets.start_action_loop()
        self.set_state("playing")

    def end_game(self) -> None:
        self.auto_clicker.stop()
        self.assets.stop_action_loop()
        self.is_pressed = False
        self.set_state("game_over_sound")
        self.pending_after_sound = "after_game_over"
        self.pending_channel = self.assets.play("gameOver")

    def after_game_over_sound(self) -> None:
        if self.score < self.score_store.best_value():
            self.set_state("bad_score_1")
            self.pending_after_sound = "bad_score_2"
            self.pending_channel = self.assets.play("miernyWynik")
        else:
            self.set_state("final_score")
            self.pending_after_sound = "name_input"
            self.pending_channel = self.assets.play("najwyzszyWynik")

    def show_name_input(self) -> None:
        self.set_state("name_input")
        self.pending_after_sound = None
        self.pending_channel = None
        self.assets.play("wpiszLogin")

    def show_scoreboard_with_sound(self) -> None:
        self.set_state("scoreboard_sound")
        self.pending_after_sound = "scoreboard_restart_hint"
        self.pending_channel = self.assets.play("kapitanDupa")

    def show_scoreboard_restart_hint(self) -> None:
        self.set_state("scoreboard")
        self.pending_after_sound = None
        self.pending_channel = None
        self.assets.play("sprobujJeszczeRaz")

    def restart(self) -> None:
        self.score = 0
        self.is_pressed = False
        self.name_buffer = ""
        self.auto_clicker.stop()
        self.start_intro()

    def update_sound_transitions(self) -> None:
        if self.state == "playing":
            self.assets.update_action_loop()
            self.auto_clicker.update(
                self.press_auto_button,
                self.release_auto_button,
            )

        if self.pending_channel is None:
            return

        if self.pending_channel.get_busy():
            return

        action = self.pending_after_sound
        self.pending_channel = None
        self.pending_after_sound = None

        if action == "start_game":
            self.start_game()
        elif action == "after_game_over":
            self.after_game_over_sound()
        elif action == "bad_score_2":
            self.set_state("bad_score_2")
            self.pending_after_sound = "bad_score_3"
            self.pending_channel = self.assets.play("kapitanDupa")
        elif action == "bad_score_3":
            self.set_state("scoreboard")
            self.pending_after_sound = None
            self.pending_channel = None
            self.assets.play("sprobujJeszczeRaz")
        elif action == "name_input":
            self.show_name_input()
        elif action == "scoreboard_restart_hint":
            self.show_scoreboard_restart_hint()

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

            if self.state == "menu":
                self.handle_menu_event(event)
            elif self.state == "playing":
                self.handle_playing_event(event)
            elif self.state == "name_input":
                self.handle_name_input_event(event)
            elif self.state == "scoreboard":
                self.handle_scoreboard_event(event)

    def handle_menu_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.start_intro()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.start_intro()

    def handle_playing_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_7 and event.mod & pygame.KMOD_ALT:
                self.auto_clicker.toggle()
                return

            self.is_pressed = True

        elif event.type == pygame.KEYUP:
            if self.is_pressed:
                self.register_hit()
            self.is_pressed = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.is_pressed = True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.is_pressed:
                self.register_hit()
            self.is_pressed = False

    def handle_name_input_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_RETURN:
            if self.name_buffer:
                self.score_store.add_score(self.name_buffer, self.score)
                self.name_buffer = ""
                self.show_scoreboard_with_sound()

        elif event.key == pygame.K_BACKSPACE:
            self.name_buffer = self.name_buffer[:-1]

        elif len(self.name_buffer) < 5 and event.unicode and event.unicode.isprintable():
            self.name_buffer += event.unicode.upper()

    def handle_scoreboard_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                self.restart()
            elif event.key == pygame.K_ESCAPE:
                self.set_state("menu")

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.restart()

    def register_hit(self) -> None:
        self.score += POINTS_PER_HIT

    def press_auto_button(self) -> None:
        self.is_pressed = True

    def release_auto_button(self) -> None:
        if self.is_pressed:
            self.register_hit()

        self.is_pressed = False

    def draw_text(
        self,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        center: tuple[int, int],
    ) -> pygame.Rect:
        surface = font.render(text.upper(), True, color)
        rect = surface.get_rect(center=center)
        self.screen.blit(surface, rect)
        return rect

    def draw_image_centered(self, key: str, center: tuple[int, int]) -> pygame.Rect:
        image = self.assets.image(key)
        rect = image.get_rect(center=center)
        self.screen.blit(image, rect)
        return rect

    def draw_panel(self, rect: pygame.Rect) -> None:
        pygame.draw.rect(self.screen, GREEN, rect, width=3, border_radius=10)

    def draw_menu(self) -> None:
        self.draw_image_centered("start", (WIDTH // 2, HEIGHT // 2))
        self.draw_bottom_hud(ROUND_SECONDS)

    def draw_starting(self) -> None:
        if int((time.monotonic() - self.state_started_at) * 8) % 2 == 0:
            self.draw_image_centered("start", (WIDTH // 2, HEIGHT // 2))

        self.draw_bottom_hud(ROUND_SECONDS)

    def draw_player(self) -> None:
        key = "active" if self.is_pressed else "deactive"
        self.draw_image_centered(key, (WIDTH // 2, HEIGHT // 2))

    def draw_bottom_hud(self, seconds_left: int) -> None:
        panel_h = self.ui(70)
        panel_y = HEIGHT - self.ui(95)

        score_w = self.ui(170)
        hit_w = self.ui(320)
        timer_w = self.ui(170)
        gap = self.ui(30)

        total_w = score_w + hit_w + timer_w + gap * 2
        start_x = (WIDTH - total_w) // 2

        score_rect = pygame.Rect(start_x, panel_y, score_w, panel_h)
        hit_rect = pygame.Rect(score_rect.right + gap, panel_y, hit_w, panel_h)
        timer_rect = pygame.Rect(hit_rect.right + gap, panel_y, timer_w, panel_h)

        self.draw_panel(score_rect)
        self.draw_panel(hit_rect)
        self.draw_panel(timer_rect)

        self.draw_text("score", self.font, GREEN, (score_rect.centerx, score_rect.y + self.ui(22)))
        self.draw_text(str(self.score), self.font, GREEN, (score_rect.centerx, score_rect.y + self.ui(50)))

        self.draw_text("hit", self.font, GREEN, (hit_rect.x + self.ui(45), hit_rect.centery))

        hit_image = self.assets.image("hit")
        hit_red_image = self.assets.image("hit_red")

        hit_image_rect = hit_image.get_rect()
        hit_image_rect.midleft = (hit_rect.x + self.ui(80), hit_rect.centery)

        self.screen.blit(hit_image, hit_image_rect)

        red_hits = min(HITS_TO_SHOW, self.score // 100)

        if red_hits > 0:
            part_width = hit_image.get_width() / HITS_TO_SHOW
            red_width = int(part_width * red_hits)

            red_source_rect = pygame.Rect(
                0,
                0,
                red_width,
                hit_image.get_height(),
            )

            self.screen.blit(
                hit_red_image,
                hit_image_rect.topleft,
                red_source_rect,
            )

        self.draw_text("shot", self.font, GREEN, (timer_rect.centerx, timer_rect.y + self.ui(22)))
        self.draw_text(f"{seconds_left} sek", self.font, GREEN, (timer_rect.centerx, timer_rect.y + self.ui(50)))

    def draw_playing(self) -> None:
        elapsed = time.monotonic() - self.start_time
        seconds_left = max(0, ROUND_SECONDS - int(elapsed))

        if elapsed >= ROUND_SECONDS + 1:
            self.end_game()
            return

        self.draw_player()
        self.draw_bottom_hud(seconds_left)

    def draw_game_over_sound(self) -> None:
        if int((time.monotonic() - self.state_started_at) * 8) % 2 == 0:
            self.draw_image_centered("gameover", (WIDTH // 2, HEIGHT // 2))
        self.draw_bottom_hud(0)

    def draw_bad_score(self) -> None:
        self.draw_image_centered("restart", (WIDTH // 2, HEIGHT // 2))
        self.draw_text(f"score: {self.score}", self.big_font, GREEN, (WIDTH // 2, HEIGHT // 2 + 140))

    def draw_final_score(self) -> None:
        blink = int((time.monotonic() - self.state_started_at) * 5) % 2 == 0
        if blink:
            self.draw_text("!", self.huge_font, GREEN, (WIDTH // 2, HEIGHT // 2 - 110))
            self.draw_text(f"score: {self.score}", self.big_font, GREEN, (WIDTH // 2, HEIGHT // 2 + 10))

    def draw_name_input(self) -> None:
        self.draw_text("login:", self.big_font, GREEN, (WIDTH // 2, HEIGHT // 2 - 80))
        shown_name = self.name_buffer if self.name_buffer else "*****"
        self.draw_text(shown_name, self.huge_font, GREEN, (WIDTH // 2, HEIGHT // 2 + 25))

    def draw_scoreboard(self) -> None:
        self.draw_text("scoreboard", self.big_font, GREEN, (WIDTH // 2, 90))

        scores = self.score_store.load()[:10]
        if not scores:
            self.draw_text("brak wynikow", self.font, GREEN, (WIDTH // 2, HEIGHT // 2))
        else:
            for index, score in enumerate(scores, start=1):
                self.draw_text(
                    f"{index}. {score.name}: {score.value}",
                    self.font,
                    GREEN,
                    (WIDTH // 2, 130 + index * 34),
                )

    def draw(self) -> None:
        self.screen.fill(BG)

        if self.state == "menu":
            self.draw_menu()
        elif self.state == "starting":
            self.draw_starting()
        elif self.state == "playing":
            self.draw_playing()
        elif self.state == "game_over_sound":
            self.draw_game_over_sound()
        elif self.state in ("bad_score_1", "bad_score_2"):
            self.draw_bad_score()
        elif self.state == "final_score":
            self.draw_final_score()
        elif self.state == "name_input":
            self.draw_name_input()
        elif self.state in ("scoreboard_sound", "scoreboard"):
            self.draw_scoreboard()

        pygame.display.flip()

    def run(self) -> None:
        while True:
            self.handle_events()
            self.update_sound_transitions()
            self.draw()
            self.clock.tick(FPS)
