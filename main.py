import arcade
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, WINDOW_TITLE
from views import MenuView


def main():
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, WINDOW_TITLE)
    menu_view = MenuView()
    window.show_view(menu_view)
    arcade.run()


if __name__ == "__main__":
    main()
