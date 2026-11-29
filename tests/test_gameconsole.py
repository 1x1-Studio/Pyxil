import unittest
from unittest.mock import Mock, patch

from pyxil.framework.gameconsole import GameConsole


class TestGameConsole(unittest.TestCase):

    @patch("pyxil.framework.gameconsole.curses")
    def test_initializes_and_displays_curses_screen(self, curses):
        stdscr = Mock()
        curses.initscr.return_value = stdscr

        console = GameConsole()

        curses.initscr.assert_called_once_with()
        curses.noecho.assert_called_once_with()
        curses.cbreak.assert_called_once_with()
        stdscr.keypad.assert_called_once_with(True)
        stdscr.clear.assert_called_once_with()
        stdscr.refresh.assert_called_once_with()
        self.assertIs(console.get_stdscr(), stdscr)

    @patch("pyxil.framework.gameconsole.curses")
    def test_close_restores_terminal_only_once(self, curses):
        stdscr = Mock()
        curses.initscr.return_value = stdscr
        console = GameConsole()

        console.close()
        console.close()

        stdscr.keypad.assert_any_call(False)
        curses.nocbreak.assert_called_once_with()
        curses.echo.assert_called_once_with()
        curses.endwin.assert_called_once_with()
