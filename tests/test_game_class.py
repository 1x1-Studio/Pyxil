import unittest
from datetime import timedelta

import pyxil.framework
from pyxil.framework.graphics import SpriteBatch


class GameTest(pyxil.framework.Game):
    def __init__(self, console: bool = False):
        super().__init__(console=console)

    def initialize(self):
        return super().initialize()

    def update(self, gameTime: None):
        return super().update(gameTime)

    def draw(self, spriteBatch: None):
        return super().draw(spriteBatch)


class GameTestWithError(pyxil.framework.Game):
    def __init__(self, console: bool = False):
        super().__init__(console=console)

    def initialize(self):
        return super().initialize()

    def update(self, gameTime: None):
        return super().update(gameTime)

    def draw(self, spriteBatch: None):
        return super().draw(spriteBatch)


class TestGameClass(unittest.TestCase):

    def test_create_game_instance(self):
        game = GameTest()
        
        self.assertIsInstance(game, pyxil.framework.Game)
        self.assertIsInstance(game.spriteBatch, SpriteBatch)
        self.assertIsInstance(game.gameTime, pyxil.framework.GameTime)
        self.assertIsInstance(game.gameWindow, (pyxil.framework.GameWindow, pyxil.framework.GameConsole))

    def test_create_game_console(self):
        game = GameTest(console=True)

        self.assertIsInstance(game, pyxil.framework.Game)
        self.assertIsInstance(game.spriteBatch, type(None))
        self.assertIsInstance(game.gameTime, pyxil.framework.GameTime)
        self.assertIsInstance(game.gameWindow, pyxil.framework.GameConsole)

    def test_game_loop(self):
        game = GameTest(console=True)
        counter_update = 0
        i = 5

        while i >= 1:
            game.update(game.gameTime)
            game.draw(None)
            counter_update = counter_update + 1
            i = i - 1
        
        self.assertEqual(counter_update, 5)

    def test_game_time_initial_state(self):
        gameTime = pyxil.framework.GameTime()

        self.assertEqual(gameTime.totalGameTime, timedelta())
        self.assertEqual(gameTime.elapsedGameTime, timedelta())
        self.assertFalse(gameTime.isRunningSlowly)

    def test_game_time_advances(self):
        gameTime = pyxil.framework.GameTime()
        elapsed = timedelta(milliseconds=16)

        gameTime._advance(elapsed)
        gameTime._advance(elapsed)

        self.assertEqual(gameTime.elapsedGameTime, elapsed)
        self.assertEqual(gameTime.totalGameTime, elapsed * 2)

    def test_game_time_rejects_negative_elapsed_time(self):
        gameTime = pyxil.framework.GameTime()

        with self.assertRaises(ValueError):
            gameTime._advance(timedelta(milliseconds=-1))

    def test_game_time_reset(self):
        gameTime = pyxil.framework.GameTime(
            timedelta(seconds=1),
            timedelta(milliseconds=16),
            True,
        )

        gameTime._reset()

        self.assertEqual(gameTime.totalGameTime, timedelta())
        self.assertEqual(gameTime.elapsedGameTime, timedelta())
        self.assertFalse(gameTime.isRunningSlowly)

    def test_snake_case_aliases_are_not_exposed(self):
        game = GameTest(console=True)
        gameTime = pyxil.framework.GameTime()

        self.assertFalse(hasattr(game, "target_elapsed_game_time"))
        self.assertFalse(hasattr(gameTime, "total_game_time"))
        self.assertFalse(hasattr(gameTime, "elapsed_game_time"))
        self.assertFalse(hasattr(gameTime, "is_running_slowly"))

    def test_mutating_methods_are_private(self):
        gameTime = pyxil.framework.GameTime()

        self.assertFalse(hasattr(gameTime, "advance"))
        self.assertFalse(hasattr(gameTime, "reset"))
        self.assertTrue(callable(gameTime._advance))
        self.assertTrue(callable(gameTime._reset))
