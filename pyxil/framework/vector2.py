
class Vector2(object):
    def __init__(
            self,
            x: int = 0,
            y: int = 0
        ):
        self.__x = x
        self.__y = y

    @property
    def x(self):
        return self.__x

    @property
    def y(self):
        return self.__y

    @staticmethod
    def zero():
        return Vector2(0, 0)