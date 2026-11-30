"""Core classes for creating and running Pyxil applications."""

import time
from datetime import timedelta
from typing import Union

from pyxil.framework.gametime import GameTime
from pyxil.framework.gamewindow import GameWindow
from pyxil.framework.gameconsole import GameConsole

from pyxil.framework.graphics import GraphicsDevice, SpriteBatch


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
        self.running = True
        self.gameWindow: Union[GameWindow, GameConsole] = self.__set_window(console)
        self.graphicsDevice: Union[GraphicsDevice, None] = (
            self.gameWindow.graphics_device
            if isinstance(self.gameWindow, GameWindow)
            else None
        )
        self.spriteBatch: Union[SpriteBatch, None] = (
            SpriteBatch(self.graphicsDevice)
            if self.graphicsDevice is not None
            else None
        )
        self.gameTime: GameTime = GameTime()
        self._lastFrameTime = None
        self._targetElapsedGameTime = timedelta(seconds=1 / 60)
        self.initialize()

    @property
    def targetElapsedGameTime(self):
        """timedelta: Desired elapsed time for each game frame."""
        return self._targetElapsedGameTime

    @targetElapsedGameTime.setter
    def targetElapsedGameTime(self, value):
        """Set the desired elapsed time for each game frame.

        Args:
            value (timedelta): A positive frame interval.

        Raises:
            TypeError: If ``value`` is not a :class:`datetime.timedelta`.
            ValueError: If ``value`` is zero or negative.
        """
        if not isinstance(value, timedelta):
            raise TypeError("targetElapsedGameTime must be a datetime.timedelta")
        if value <= timedelta():
            raise ValueError("targetElapsedGameTime must be greater than zero")
        self._targetElapsedGameTime = value

    def tick(self):
        """Measure and apply elapsed time for the next game frame.

        The first call starts the clock and reports no elapsed time. Subsequent
        calls use a monotonic high-resolution timer and update
        :attr:`gameTime`.

        Returns:
            GameTime: The timing information associated with the current frame.
        """
        currentTime = time.perf_counter()

        if self._lastFrameTime is None:
            elapsed = timedelta()
        else:
            elapsed = timedelta(
                seconds=max(0.0, currentTime - self._lastFrameTime)
            )

        self._lastFrameTime = currentTime
        isRunningSlowly = elapsed > self._targetElapsedGameTime * 2
        self.gameTime._advance(elapsed, isRunningSlowly)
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

        Notes:
            When ``gameTime`` is this game's :attr:`gameTime` instance,
            :meth:`tick` advances the timing state before the override completes.
        """
        if isinstance(self.gameWindow, GameWindow):
            device = self.gameWindow.graphics_device
            device.process_events()

            if device.should_close:
                self.running = False
            else:
                device.clear()
        
        if gameTime is self.gameTime:
            self.tick()

    def draw(self, spriteBatch: Union[SpriteBatch, None]):
        """Render the current game frame.

        Args:
            spriteBatch (None | SpriteBatch): The sprite batch used to submit
                graphics for rendering. Pass ``None`` when rendering is not
                needed or is handled by another mechanism.
        """
        if self.graphicsDevice is None or self.graphicsDevice.is_closed:
            return
        if self.graphicsDevice.should_close:
            if self.spriteBatch is not None:
                self.spriteBatch.close()
            self.gameWindow.close()
            return
        self.graphicsDevice.present()

    def __set_window(self, console: bool):
        """Create the window or console appropriate for this game instance.

        Returns:
            GameWindow | GameConsole: A graphical window when a sprite batch is
                available, otherwise a console window.
        """
        return GameConsole() if console else GameWindow()
