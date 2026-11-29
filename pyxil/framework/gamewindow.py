from pyxil.framework.vector2 import Vector2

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
        pass
