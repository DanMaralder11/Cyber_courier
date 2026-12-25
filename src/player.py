# Move person
import math
import arcade
from constants import (
    PLAYER_BASE_SPEED,
    TURBO_MULTIPLIER,
    TURBO_ENERGY_COST,
    TURBO_DURATION,
    INVULNERABILITY_DURATION,
    MAX_HEALTH,
    MAX_ENERGY,
    SCREEN_WIDTH,
    SCREEN_HEIGHT
)

class Player(arcade.Sprite):
    """Класс игрока (Кибер-курьер на ховерборде). Отвечает за REQ-02 и REQ-03."""

    def __init__(self, image_path: str = None, scale: float = 1.0):
        super().__init__()

        if image_path:
            self.texture = arcade.load_texture(image_path)
        else:
            self.texture = arcade.make_soft_square_texture(40, arcade.color.CYAN, outer_alpha=255)
        self.scale = scale

        self.center_x = SCREEN_WIDTH // 2
        self.center_y = SCREEN_HEIGHT // 2

        # Характеристики
        self.health = MAX_HEALTH
        self.energy = MAX_ENERGY
        self.has_package = False

        self.is_turbo = False
        self.turbo_timer = 0.0

        self.is_invulnerable = False
        self.invuln_timer = 0.0

        self.keys_pressed = {
            "up": False,
            "down": False,
            "left": False,
            "right": False,
        }

        # Текстовый объект для показателя заряда в левом верхнем углу
        self.energy_text = arcade.Text(
            text=f"Энергия: {self.energy}%",
            x=20,
            y=SCREEN_HEIGHT - 30,
            color=arcade.color.WHITE,
            font_size=14,
            bold=True,
        )

    def reset(self):
        """Сброс параметров игрока при старте новой партии."""
        self.center_x = SCREEN_WIDTH // 2
        self.center_y = SCREEN_HEIGHT // 2
        self.health = MAX_HEALTH
        self.energy = MAX_ENERGY
        self.has_package = False
        self.is_turbo = False
        self.turbo_timer = 0.0
        self.is_invulnerable = False
        self.invuln_timer = 0.0
        self.alpha = 255

    def activate_turbo(self):
        """Активация способности «Турбо-рывок» (REQ-03)."""
        if self.energy >= TURBO_ENERGY_COST and not self.is_turbo:
            self.energy -= TURBO_ENERGY_COST
            self.is_turbo = True
            self.turbo_timer = TURBO_DURATION

    def can_take_damage(self) -> bool:
        """Проверка, может ли игрок получить урон."""
        return not (self.is_turbo or self.is_invulnerable)

    def take_damage(self, amount: int = 1) -> bool:
        """Получение урона от дрона (REQ-06)."""
        if not self.can_take_damage():
            return False

        self.health = max(0, self.health - amount)
        self.is_invulnerable = True
        self.invuln_timer = INVULNERABILITY_DURATION
        return True

    def on_key_press(self, key: int):
        """Обработка нажатия клавиш управления."""
        if key in (arcade.key.W, arcade.key.UP):
            self.keys_pressed["up"] = True
        elif key in (arcade.key.S, arcade.key.DOWN):
            self.keys_pressed["down"] = True
        elif key in (arcade.key.A, arcade.key.LEFT):
            self.keys_pressed["left"] = True
        elif key in (arcade.key.D, arcade.key.RIGHT):
            self.keys_pressed["right"] = True
        elif key == arcade.key.SPACE:
            self.activate_turbo()

    def on_key_release(self, key: int):
        """Обработка отпускания клавиш управления."""
        if key in (arcade.key.W, arcade.key.UP):
            self.keys_pressed["up"] = False
        elif key in (arcade.key.S, arcade.key.DOWN):
            self.keys_pressed["down"] = False
        elif key in (arcade.key.A, arcade.key.LEFT):
            self.keys_pressed["left"] = False
        elif key in (arcade.key.D, arcade.key.RIGHT):
            self.keys_pressed["right"] = False

    def update(self, delta_time: float = 1 / 60):
        """Обновление позиции и таймеров каждый кадр."""
        if self.is_turbo:
            self.turbo_timer -= delta_time
            if self.turbo_timer <= 0:
                self.is_turbo = False
                self.turbo_timer = 0.0

        if self.is_invulnerable:
            self.invuln_timer -= delta_time
            self.alpha = 100 if int(self.invuln_timer * 10) % 2 == 0 else 255
            if self.invuln_timer <= 0:
                self.is_invulnerable = False
                self.invuln_timer = 0.0
                self.alpha = 255
        elif self.is_turbo:
            self.alpha = 180
        else:
            self.alpha = 255

        dx = 0.0
        dy = 0.0
        if self.keys_pressed["up"]:
            dy += 1.0
        if self.keys_pressed["down"]:
            dy -= 1.0
        if self.keys_pressed["left"]:
            dx -= 1.0
        if self.keys_pressed["right"]:
            dx += 1.0

        if dx != 0.0 and dy != 0.0:
            length = math.hypot(dx, dy)
            dx /= length
            dy /= length

        current_speed = PLAYER_BASE_SPEED * (TURBO_MULTIPLIER if self.is_turbo else 1.0)
        self.center_x += dx * current_speed * delta_time
        self.center_y += dy * current_speed * delta_time

        if dx != 0.0 or dy != 0.0:
            self.angle = math.degrees(math.atan2(dy, dx)) - 90

        half_w = self.width / 2
        half_h = self.height / 2

        if self.center_x < half_w:
            self.center_x = half_w
        elif self.center_x > SCREEN_WIDTH - half_w:
            self.center_x = SCREEN_WIDTH - half_w

        if self.center_y < half_h:
            self.center_y = half_h
        elif self.center_y > SCREEN_HEIGHT - half_h:
            self.center_y = SCREEN_HEIGHT - half_h

    def draw_energy_bar(self):
        """Отрисовка показателя заряда и шкалы ускорения в левом верхнем углу."""
        bar_x = 20
        bar_y = SCREEN_HEIGHT - 60
        bar_width = 200
        bar_height = 18

        # Обновляем текст над шкалой
        self.energy_text.text = f"Заряд ускорения: {int(self.energy)}%"
        self.energy_text.draw()

        # Тёмный фон под шкалой
        arcade.draw_lbwh_rectangle_filled(
            bar_x, bar_y, bar_width, bar_height, arcade.color.DARK_SLATE_GRAY
        )

        # Цвет заполнения: ярко-голубой (хватает на рывок) или красный (меньше 30%)
        fill_ratio = max(0.0, min(1.0, self.energy / MAX_ENERGY))
        fill_width = bar_width * fill_ratio
        bar_color = arcade.color.CYAN if self.energy >= TURBO_ENERGY_COST else arcade.color.CORAL_RED

        if fill_width > 0:
            arcade.draw_lbwh_rectangle_filled(
                bar_x, bar_y, fill_width, bar_height, bar_color
            )

        # Белая рамка вокруг шкалы
        arcade.draw_lbwh_rectangle_outline(
            bar_x, bar_y, bar_width, bar_height, arcade.color.WHITE, border_width=2
        )


if __name__ == "__main__":
    class TestPlayerWindow(arcade.Window):
        def __init__(self):
            super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, "Тест модуля игрока — Новак Д.И.")
            arcade.set_background_color(arcade.color.DARK_MIDNIGHT_BLUE)
            self.player_list = arcade.SpriteList()
            self.player = Player()
            self.player_list.append(self.player)

        def on_draw(self):
            self.clear()
            self.player_list.draw()
            self.player.draw_energy_bar()

        def on_update(self, delta_time: float):
            self.player.update(delta_time)

        def on_key_press(self, key: int, modifiers: int):
            self.player.on_key_press(key)

        def on_key_release(self, key: int, modifiers: int):
            self.player.on_key_release(key)

    window = TestPlayerWindow()
    arcade.run()
