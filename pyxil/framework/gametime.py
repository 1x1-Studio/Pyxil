from datetime import timedelta


class GameTime(object):
    totalGameTime: timedelta
    elapsedGameTime: timedelta
    isRunningSlowly: bool
