import arcade
from constants import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    WINDOW_TITLE,
    TARGET_DELIVERIES,
    DELIVERY_SCORE,
    COMBO_DELIVERY_SCORE,
    COMBO_TIME_LIMIT,
)
from entities import Player, Package, DropZone
from storage import load_high_score, save_high_score


class MenuView(arcade.View):
    """Стартовый экран игры (REQ-01)."""

    def __init__(self):
        super().__init__()
        self.high_score = load_high_score()

        # Прямоугольники кнопок: (x_левый, y_нижний, ширина, высота)
        self.play_btn = (SCREEN_WIDTH / 2 - 120, SCREEN_HEIGHT / 2 - 20, 240, 55)
        self.exit_btn = (SCREEN_WIDTH / 2 - 120, SCREEN_HEIGHT / 2 - 100, 240, 55)

        self.hover_play = False
        self.hover_exit = False

        self.title_text = arcade.Text(
            WINDOW_TITLE.upper(),
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT * 0.72,
            arcade.color.CYAN,
            font_size=44,
            bold=True,
            anchor_x="center",
        )
        self.record_text = arcade.Text(
            f"Лучший рекорд: {self.high_score}",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT * 0.60,
            arcade.color.GOLD,
            font_size=20,
            anchor_x="center",
        )
        self.play_label = arcade.Text(
            "Играть",
            SCREEN_WIDTH / 2,
            self.play_btn[1] + 16,
            arcade.color.BLACK,
            font_size=20,
            bold=True,
            anchor_x="center",
        )
        self.exit_label = arcade.Text(
            "Выход",
            SCREEN_WIDTH / 2,
            self.exit_btn[1] + 16,
            arcade.color.WHITE,
            font_size=20,
            bold=True,
            anchor_x="center",
        )

    def on_show_view(self):
        arcade.set_background_color(arcade.color.DARK_MIDNIGHT_BLUE)
        self.high_score = load_high_score()
        self.record_text.text = f"Лучший рекорд: {self.high_score}"

    @staticmethod
    def _is_inside(x: float, y: float, rect: tuple[float, float, float, float]) -> bool:
        rx, ry, rw, rh = rect
        return rx <= x <= rx + rw and ry <= y <= ry + rh

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float):
        self.hover_play = self._is_inside(x, y, self.play_btn)
        self.hover_exit = self._is_inside(x, y, self.exit_btn)

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int):
        if button != arcade.MOUSE_BUTTON_LEFT:
            return

        if self._is_inside(x, y, self.play_btn):
            game_view = GameView()
            game_view.setup()
            self.window.show_view(game_view)
        elif self._is_inside(x, y, self.exit_btn):
            arcade.exit()

    def on_key_press(self, key: int, modifiers: int):
        # Дополнительно: запуск игры по Enter
        if key == arcade.key.ENTER:
            game_view = GameView()
            game_view.setup()
            self.window.show_view(game_view)

    def on_draw(self):
        self.clear()
        self.title_text.draw()
        self.record_text.draw()

        # Кнопка «Играть»
        play_color = arcade.color.AQUA if self.hover_play else arcade.color.CYAN
        arcade.draw_lbwh_rectangle_filled(*self.play_btn, play_color)
        arcade.draw_lbwh_rectangle_outline(*self.play_btn, arcade.color.WHITE, 2)
        self.play_label.draw()

        # Кнопка «Выход»
        exit_color = arcade.color.SLATE_GRAY if self.hover_exit else arcade.color.DARK_SLATE_GRAY
        arcade.draw_lbwh_rectangle_filled(*self.exit_btn, exit_color)
        arcade.draw_lbwh_rectangle_outline(*self.exit_btn, arcade.color.WHITE, 2)
        self.exit_label.draw()


class GameView(arcade.View):
    """Основной игровой экран с циклом доставки посылок (REQ-04)."""

    def __init__(self):
        super().__init__()
        self.player: Player | None = None
        self.player_list = arcade.SpriteList()
        self.package_list = arcade.SpriteList()
        self.dropzone_list = arcade.SpriteList()

        self.score = 0
        self.delivered_count = 0
        self.high_score = 0
        self.delivery_timer = 0.0

        self.hud_text = arcade.Text(
            "",
            SCREEN_WIDTH - 20,
            SCREEN_HEIGHT - 30,
            arcade.color.WHITE,
            font_size=14,
            bold=True,
            anchor_x="right",
        )

    def setup(self):
        arcade.set_background_color(arcade.color.DARK_MIDNIGHT_BLUE)
        self.player_list.clear()
        self.package_list.clear()
        self.dropzone_list.clear()

        self.player = Player()
        self.player_list.append(self.player)

        self.score = 0
        self.delivered_count = 0
        self.high_score = load_high_score()
        self.delivery_timer = 0.0

        self.spawn_package()

    def spawn_package(self):
        self.package_list.clear()
        self.package_list.append(Package(self.player))

    def spawn_drop_zone(self):
        self.dropzone_list.clear()
        self.dropzone_list.append(DropZone(self.player))

    def on_update(self, delta_time: float):
        if not self.player:
            return

        self.player.update(delta_time)

        if not self.player.has_package:
            picked = arcade.check_for_collision_with_list(self.player, self.package_list)
            if picked:
                for pkg in picked:
                    pkg.remove_from_sprite_lists()
                self.player.has_package = True
                self.delivery_timer = 0.0
                self.spawn_drop_zone()
        else:
            self.delivery_timer += delta_time
            reached = arcade.check_for_collision_with_list(self.player, self.dropzone_list)
            if reached:
                for zone in reached:
                    zone.remove_from_sprite_lists()

                self.player.has_package = False
                self.delivered_count += 1

                if self.delivery_timer <= COMBO_TIME_LIMIT:
                    self.score += COMBO_DELIVERY_SCORE
                else:
                    self.score += DELIVERY_SCORE

                if self.score > self.high_score:
                    self.high_score = self.score
                    save_high_score(self.high_score)

                if self.delivered_count >= TARGET_DELIVERIES:
                    self.window.show_view(MenuView())
                else:
                    self.spawn_package()

    def on_draw(self):
        self.clear()
        self.dropzone_list.draw()
        self.package_list.draw()
        self.player_list.draw()

        if self.player and self.player.has_package:
            arcade.draw_circle_outline(
                self.player.center_x,
                self.player.center_y,
                28,
                arcade.color.GOLD,
                border_width=2,
            )

        if self.player:
            self.player.draw_energy_bar()

        self.hud_text.text = (
            f"Доставки: {self.delivered_count}/{TARGET_DELIVERIES}  |  "
            f"Счёт: {self.score}  |  Рекорд: {self.high_score}"
        )
        self.hud_text.draw()

    def on_key_press(self, key: int, modifiers: int):
        if self.player:
            self.player.on_key_press(key)

    def on_key_release(self, key: int, modifiers: int):
        if self.player:
            self.player.on_key_release(key)
