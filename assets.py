from __future__ import annotations

import random
import pygame

from config import IMAGES_DIR, IMAGE_SCALE, RED, SOUNDS_DIR, UI_SCALE


class AssetManager:
    def __init__(self) -> None:
        self.images: dict[str, pygame.Surface] = {}
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self.current_loop_name: str | None = None
        self.current_loop_channel: pygame.mixer.Channel | None = None

    @staticmethod
    def scale_size(size: tuple[int, int]) -> tuple[int, int]:
        return int(size[0] * IMAGE_SCALE), int(size[1] * IMAGE_SCALE)

    def load_image(
        self,
        key: str,
        filename: str,
        max_size: tuple[int, int] | None = None,
    ) -> None:
        path = IMAGES_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Brakuje pliku obrazu: {path}")

        image = pygame.image.load(str(path)).convert_alpha()
        image = self.crop_visible_area(image)

        if max_size:
            image = self.scale_to_fit(image, max_size)

        self.images[key] = image

    def load_sound(self, key: str, filename: str) -> None:
        path = SOUNDS_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Brakuje pliku dźwięku: {path}")

        self.sounds[key] = pygame.mixer.Sound(str(path))

    @staticmethod
    def crop_visible_area(image: pygame.Surface) -> pygame.Surface:
        visible_rect = image.get_bounding_rect()

        if visible_rect.width == 0 or visible_rect.height == 0:
            return image

        cropped = pygame.Surface(visible_rect.size, pygame.SRCALPHA)
        cropped.blit(image, (0, 0), visible_rect)
        return cropped

    @staticmethod
    def scale_to_fit(
        image: pygame.Surface,
        max_size: tuple[int, int],
    ) -> pygame.Surface:
        max_w, max_h = max_size
        width, height = image.get_size()

        factor = min(max_w / width, max_h / height)
        new_size = (
            max(1, int(width * factor)),
            max(1, int(height * factor)),
        )
        return pygame.transform.smoothscale(image, new_size)

    @staticmethod
    def recolor_surface(
        image: pygame.Surface,
        color: tuple[int, int, int],
    ) -> pygame.Surface:
        result = pygame.Surface(image.get_size(), pygame.SRCALPHA)

        width, height = image.get_size()
        for x in range(width):
            for y in range(height):
                alpha = image.get_at((x, y)).a
                if alpha > 0:
                    result.set_at((x, y), (*color, alpha))

        return result

    def load_all(self) -> None:
        self.load_image("start", "start.svg", self.scale_size((260, 180)))
        self.load_image("restart", "restart.svg", self.scale_size((260, 180)))
        self.load_image("active", "draw_B.svg", self.scale_size((260, 260)))
        self.load_image("deactive", "draw_A.svg", self.scale_size((260, 260)))
        self.load_image("gameover", "gameover.svg", self.scale_size((520, 220)))

        self.load_image("hit", "indicator.svg", (int(230 * UI_SCALE), int(32 * UI_SCALE)))
        self.images["hit_red"] = self.recolor_surface(self.images["hit"], RED)

        for key, filename in {
            "jakBabe": "jakBabe.mp3",
            "truTuTu": "truTuTu.mp3",
            "noCoJest": "noCoJest.mp3",
            "dlaczego": "dlaczego.mp3",
            "gameOver": "gameOver.mp3",
            "zCalychSil": "zCalychSil.mp3",
            "wpiszLogin": "wpiszLogin.mp3",
            "nicNieCzuje": "nicNieCzuje.mp3",
            "kapitanDupa": "kapitanDupa.mp3",
            "miernyWynik": "miernyWynik.mp3",
            "sprobujJeszczeRaz": "sprobujJeszczeRaz.mp3",
            "rundaPierwsza": "rundaPierwsza.mp3",
            "najwyzszyWynik": "najwyzszyWynik.mp3",
        }.items():
            self.load_sound(key, filename)

    def image(self, key: str) -> pygame.Surface:
        return self.images[key]

    def play(self, key: str) -> pygame.mixer.Channel:
        return self.sounds[key].play()

    def stop_many(self, keys: list[str]) -> None:
        for key in keys:
            self.sounds[key].stop()

    def start_action_loop(self) -> None:
        self.current_loop_name = "truTuTu"
        self.current_loop_channel = self.play("truTuTu")

    def stop_action_loop(self) -> None:
        self.current_loop_name = None
        self.current_loop_channel = None
        self.stop_many(
            [
                "truTuTu",
                "jakBabe",
                "dlaczego",
                "noCoJest",
                "zCalychSil",
                "nicNieCzuje",
            ]
        )

    def update_action_loop(self) -> None:
        if self.current_loop_name is None or self.current_loop_channel is None:
            return

        if self.current_loop_channel.get_busy():
            return

        if self.current_loop_name == "truTuTu":
            random_num = random.randrange(6)
            if random_num == 0:
                next_name = "nicNieCzuje"
            elif random_num == 1:
                next_name = "dlaczego"
            elif random_num == 2:
                next_name = "jakBabe"
            elif random_num == 3:
                next_name = "noCoJest"
            elif random_num == 4:
                next_name = "zCalychSil"
            else:
                next_name = "truTuTu"
        else:
            next_name = "truTuTu"

        self.current_loop_name = next_name
        self.current_loop_channel = self.play(next_name)
