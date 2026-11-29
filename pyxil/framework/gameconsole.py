import curses


class GameConsole(object):

    def __init__(self):
        self.__stdscr = curses.initscr()
        self.__closed = False
        curses.noecho()
        curses.cbreak()
        self.__stdscr.keypad(True)
        self.__stdscr.clear()
        self.__stdscr.refresh()

    def get_stdscr(self):
        return self.__stdscr

    def close(self):
        if self.__closed:
            return

        self.__stdscr.keypad(False)
        curses.nocbreak()
        curses.echo()
        curses.endwin()
        self.__closed = True
