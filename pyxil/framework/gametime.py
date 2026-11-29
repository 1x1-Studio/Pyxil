from datetime import timedelta


class GameTime(object):
    """Timing information for the current game frame.

    This is a simplified equivalent of MonoGame's ``GameTime``.  It keeps
    immutable public values and provides a small internal API for advancing
    the clock.
    """

    def __init__(
        self,
        totalGameTime=None,
        elapsedGameTime=None,
        isRunningSlowly=False,
        *,
        total_game_time=None,
        elapsed_game_time=None,
        is_running_slowly=None,
    ):
        if total_game_time is not None:
            if totalGameTime is not None:
                raise ValueError("Specify totalGameTime or total_game_time, not both")
            totalGameTime = total_game_time

        if elapsed_game_time is not None:
            if elapsedGameTime is not None:
                raise ValueError("Specify elapsedGameTime or elapsed_game_time, not both")
            elapsedGameTime = elapsed_game_time

        if is_running_slowly is not None:
            if isRunningSlowly is not False:
                raise ValueError("Specify isRunningSlowly or is_running_slowly, not both")
            isRunningSlowly = is_running_slowly

        self._total_game_time = self._validate_timedelta(
            totalGameTime if totalGameTime is not None else timedelta(),
            "totalGameTime",
        )
        self._elapsed_game_time = self._validate_timedelta(
            elapsedGameTime if elapsedGameTime is not None else timedelta(),
            "elapsedGameTime",
        )
        self._is_running_slowly = self._validate_bool(
            isRunningSlowly,
            "isRunningSlowly",
        )

    @staticmethod
    def _validate_timedelta(value, name):
        if not isinstance(value, timedelta):
            raise TypeError(f"{name} must be a datetime.timedelta")
        if value < timedelta():
            raise ValueError(f"{name} cannot be negative")
        return value

    @staticmethod
    def _validate_bool(value, name):
        if not isinstance(value, bool):
            raise TypeError(f"{name} must be a bool")
        return value

    @property
    def totalGameTime(self):
        return self._total_game_time

    @property
    def elapsedGameTime(self):
        return self._elapsed_game_time

    @property
    def isRunningSlowly(self):
        return self._is_running_slowly

    @property
    def total_game_time(self):
        return self._total_game_time

    @property
    def elapsed_game_time(self):
        return self._elapsed_game_time

    @property
    def is_running_slowly(self):
        return self._is_running_slowly

    def advance(self, elapsedGameTime, isRunningSlowly=False):
        """Advance the clock by one elapsed frame."""
        elapsed = self._validate_timedelta(elapsedGameTime, "elapsedGameTime")
        slow = self._validate_bool(isRunningSlowly, "isRunningSlowly")
        self._total_game_time += elapsed
        self._elapsed_game_time = elapsed
        self._is_running_slowly = slow

    def reset(self):
        """Reset all timing values to their initial state."""
        self._total_game_time = timedelta()
        self._elapsed_game_time = timedelta()
        self._is_running_slowly = False

    def __repr__(self):
        return (
            f"{type(self).__name__}(totalGameTime={self.totalGameTime!r}, "
            f"elapsedGameTime={self.elapsedGameTime!r}, "
            f"isRunningSlowly={self.isRunningSlowly!r})"
        )
