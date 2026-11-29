"""Timing data for a Pyxil game frame."""

from datetime import timedelta


class GameTime(object):
    """Timing information for the current game frame.

    The class tracks the total game time, elapsed time for the latest frame,
    and whether the game is running slower than its target frame interval.

    Public timing values are exposed through both camelCase and snake-case
    properties. Use :meth:`advance` to update the clock and :meth:`reset` to
    return it to its initial state.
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
        """Initialize timing information for a game.

        Args:
            totalGameTime (timedelta, optional): Total time elapsed in the game.
            elapsedGameTime (timedelta, optional): Time elapsed in the latest
                frame.
            isRunningSlowly (bool, optional): Whether the previous frame ran
                slower than the target interval.
            total_game_time (timedelta, optional): Snake-case alias for
                ``totalGameTime``.
            elapsed_game_time (timedelta, optional): Snake-case alias for
                ``elapsedGameTime``.
            is_running_slowly (bool, optional): Snake-case alias for
                ``isRunningSlowly``.

        Raises:
            TypeError: If a timing value is not a :class:`datetime.timedelta`
                or the slow-frame value is not a bool.
            ValueError: If a timing value is negative, or both camelCase and
                snake-case forms of the same value are provided.
        """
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
        """Validate and return a non-negative :class:`datetime.timedelta`."""
        if not isinstance(value, timedelta):
            raise TypeError(f"{name} must be a datetime.timedelta")
        if value < timedelta():
            raise ValueError(f"{name} cannot be negative")
        return value

    @staticmethod
    def _validate_bool(value, name):
        """Validate and return a boolean value."""
        if not isinstance(value, bool):
            raise TypeError(f"{name} must be a bool")
        return value

    @property
    def totalGameTime(self):
        """timedelta: Total time elapsed since the game started."""
        return self._total_game_time

    @property
    def elapsedGameTime(self):
        """timedelta: Time elapsed since the previous frame."""
        return self._elapsed_game_time

    @property
    def isRunningSlowly(self):
        """bool: Whether the latest frame ran slower than target performance."""
        return self._is_running_slowly

    @property
    def total_game_time(self):
        """timedelta: Snake-case alias for :attr:`totalGameTime`."""
        return self._total_game_time

    @property
    def elapsed_game_time(self):
        """timedelta: Snake-case alias for :attr:`elapsedGameTime`."""
        return self._elapsed_game_time

    @property
    def is_running_slowly(self):
        """bool: Snake-case alias for :attr:`isRunningSlowly`."""
        return self._is_running_slowly

    def advance(self, elapsedGameTime, isRunningSlowly=False):
        """Advance the clock by one elapsed frame.

        Args:
            elapsedGameTime (timedelta): Non-negative time elapsed since the
                previous frame.
            isRunningSlowly (bool, optional): Whether this frame ran slower
                than the target interval.

        Raises:
            TypeError: If ``elapsedGameTime`` is not a
                :class:`datetime.timedelta`, or ``isRunningSlowly`` is not a
                bool.
            ValueError: If ``elapsedGameTime`` is negative.
        """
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
