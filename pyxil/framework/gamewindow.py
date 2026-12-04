import glfw

from typing import Union

from pyxil.framework.vector2 import Vector2
from pyxil.framework.graphics import GraphicsDevice, PresentationParameters

class GameWindow(object):

    def __init__(
            self,
            allowAltF4:bool = True,
            allowUserResizing:bool = True,
            position: Vector2 = Vector2.zero(),
            window_title: str = "Pyxil",
            window_width: int = 840,
            window_height: int = 760,
            vertical_sync: bool = True
        ):
        self._allowAltF4 = allowAltF4
        self._allowUserResizing = allowUserResizing
        self._position = position
        self._window_title = window_title
        self._window_width = window_width
        self._window_height = window_height
        self._vertical_sync = vertical_sync
        self.__graphics_device = GraphicsDevice(
            PresentationParameters(
                window_title=self._window_title,
                resizable=self._allowUserResizing,
                back_buffer_width=self._window_width,
                back_buffer_height=self._window_height,
                vertical_sync=self._vertical_sync
            )
        )

    @property
    def graphics_device(self) -> GraphicsDevice:
        return self.__graphics_device

    def close(self) -> None:
        self.__graphics_device.close()

    def set_title(self, gameWindow, title: str):
        self._window_title = title

        if isinstance(gameWindow, GameWindow):
            rtr_window: Union[glfw._GLFWwindowPointerT, object] = gameWindow.graphics_device.window
            glfw.set_window_title(
                window=rtr_window,
                title=self._window_title
            )
