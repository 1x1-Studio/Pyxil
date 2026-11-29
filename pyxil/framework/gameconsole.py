import curses

class GameConsole(object):

    def __init__(self):
        self.__stdscr = curses.initscr()
        curses.noecho()

    def get_stdscr(self):
        return self.__stdscr
