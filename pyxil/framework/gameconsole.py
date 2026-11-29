import curses


class GameConsole(object):
    """Manage a curses terminal window for a Pyxil console application.

    The console initializes curses in a raw keyboard-friendly mode and restores
    the terminal to its previous state when :meth:`close` is called.
    """

    def __init__(self):
        """Initialize curses and prepare the standard screen.

        The initialization disables terminal echo and line buffering, enables
        keypad mode, and clears and refreshes the standard screen.
        """
        self.__stdscr = curses.initscr()
        self.__closed = False
        curses.noecho()
        curses.cbreak()
        self.__stdscr.keypad(True)
        self.__stdscr.clear()
        self.__stdscr.refresh()

    def get_stdscr(self):
        """Return the curses standard screen used by the console.

        Returns:
            curses.window: The initialized curses window.
        """
        return self.__stdscr

    def close(self):
        """Restore the terminal and shut down the curses environment.

        This method disables keypad mode, restores normal terminal buffering
        and echo, and calls the curses shutdown routine. Repeated calls have no
        additional effect.
        """
        if self.__closed:
            return

        self.__stdscr.keypad(False)
        curses.nocbreak()
        curses.echo()
        curses.endwin()
        self.__closed = True
