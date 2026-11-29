import time
from datetime import timedelta
from typing import Union

from pyxil.framework.gametime import GameTime
from pyxil.framework.gamewindow import GameWindow
from pyxil.framework.gameconsole import GameConsole

from pyxil.framework.graphics import SpriteBatch


class Game(object):
    """Base class for creating a Pyxil application.

    Override :meth:`initialize`, :meth:`update`, and :meth:`draw` to configure
    resources, implement game logic, and render the current frame.
    """

    def __init__(self, console: bool = False):
        """
        Initialize a new :class:`Game` instance.

        Args:
            console (bool, optional): Whether to use a console window. Defaults to False.
        """
        self.spriteBatch: Union[SpriteBatch, None] = SpriteBatch() if not console else None
        self.gameWindow: Union[GameWindow, GameConsole] = self.__set_window() 
        self.gameTime: GameTime = GameTime()
        self._lastFrameTime = None
        self._targetElapsedGameTime = timedelta(seconds=1 / 60)
        self.initialize()

    @property
    def targetElapsedGameTime(self):
        return self._targetElapsedGameTime

    @targetElapsedGameTime.setter
    def targetElapsedGameTime(self, value):
        if not isinstance(value, timedelta):
            raise TypeError("targetElapsedGameTime must be a datetime.timedelta")
        if value <= timedelta():
            raise ValueError("targetElapsedGameTime must be greater than zero")
        self._targetElapsedGameTime = value

    @property
    def target_elapsed_game_time(self):
        return self._targetElapsedGameTime

    @target_elapsed_game_time.setter
    def target_elapsed_game_time(self, value):
        self.targetElapsedGameTime = value

    def tick(self):
        """Measure and apply elapsed time for the next game frame."""
        currentTime = time.perf_counter()

        if self._lastFrameTime is None:
            elapsed = timedelta()
        else:
            elapsed = timedelta(
                seconds=max(0.0, currentTime - self._lastFrameTime)
            )

        self._lastFrameTime = currentTime
        isRunningSlowly = elapsed > self._targetElapsedGameTime * 2
        self.gameTime.advance(elapsed, isRunningSlowly)
        return self.gameTime

    def initialize(self):
        """Initialize the game and prepare its components.

        Override this method to create resources, configure instance variables,
        and perform one-time setup before the game starts updating.
        """
        pass

    def update(self, gameTime: None):
        """Update the game state for the current frame.

        Args:
            gameTime (None | GameTime): Information about the elapsed time and
                the current frame. Pass ``None`` only for applications that do
                not use a game loop.
        """
        if gameTime is self.gameTime:
            self.tick()
        pass

    def draw(self, spriteBatch: None):
        """Render the current game frame.

        Args:
            spriteBatch (None | SpriteBatch): The sprite batch used to submit
                graphics for rendering. Pass ``None`` when rendering is not
                needed or is handled by another mechanism.
        """
        pass

    def __set_window(self):
        if self.spriteBatch is not None:
            return GameWindow()
        return GameConsole()
