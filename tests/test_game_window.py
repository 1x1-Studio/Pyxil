import unittest


class TestGameWindow(unittest.TestCase):
    def test_game_window_initialization_set_title(self):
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
        window_object: object = gameWindow.graphics_device.window
        
        self.assertIsNotNone(window_object)
        self.assertEqual(window_object.title, "Game1")
