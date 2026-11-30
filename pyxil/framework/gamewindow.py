from pyxil.framework.vector2 import Vector2
from pyxil.framework.graphics import GraphicsDevice, PresentationParameters

class GameWindow(object):

    def __init__(
            self,
            allowAltF4:bool = True,
            allowUserResizing:bool = True,
            position: Vector2 = Vector2.zero()
        ):
        self._allowAltF4 = allowAltF4
        self._allowUserResizing = allowUserResizing
        self._position = position
        self.__graphics_device = GraphicsDevice(
            PresentationParameters(resizable=allowUserResizing)
        )

    @property
    def graphics_device(self) -> GraphicsDevice:
        return self.__graphics_device

    def close(self) -> None:
        self.__graphics_device.close()
