import unittest


class TestGameWindow(unittest.TestCase):
    def test_game_window_set_title(self):
        from pyxil.framework.gamewindow import GameWindow
        from pyxil.framework.vector2 import Vector2

        gameWindow = GameWindow(
            window_title="Game1",
            allowAltF4=True,
            allowUserResizing=True,
            position=Vector2(100, 100),
            window_width=800,
            window_height=600,
            vertical_sync=True
        )
        gameWindow.set_title(gameWindow, "Game2")

        self.assertEqual(gameWindow._window_title, "Game2")

    def test_set_title_with_wrong_title(self):
        pass