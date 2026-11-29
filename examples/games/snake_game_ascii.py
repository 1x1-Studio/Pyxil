"""A small ASCII Snake game using Pyxil's console game loop."""

import curses
import random
import time

import pyxil


class SnakeGame(pyxil.framework.Game):
    """Play Snake in the terminal with the arrow keys."""

    DIRECTIONS = {
        curses.KEY_UP: (0, -1),
        curses.KEY_DOWN: (0, 1),
        curses.KEY_LEFT: (-1, 0),
        curses.KEY_RIGHT: (1, 0),
    }

    def __init__(self):
        super().__init__(console=True)

    def initialize(self):
        self.screen = self.gameWindow.get_stdscr()
        self.screen.timeout(0)
        self.running = True
        self.game_over = False
        self.won = False
        self.score = 0
        self.direction = (1, 0)
        self.elapsed = 0.0
        self.move_interval = 0.12
        self._reset()

    def _board_bounds(self):
        height, width = self.screen.getmaxyx()
        return (1, width - 3, 3, height - 3)

    def _reset(self):
        left, right, top, bottom = self._board_bounds()
        if right < left or bottom < top:
            self.snake = []
            self.food = None
            self.game_over = True
            return

        x = (left + right) // 2
        y = (top + bottom) // 2
        self.snake = [(x, y), (x - 1, y), (x - 2, y)]
        self.direction = (1, 0)
        self.elapsed = 0.0
        self.score = 0
        self.game_over = False
        self.won = False
        self.food = self._new_food()

    def _new_food(self):
        left, right, top, bottom = self._board_bounds()
        available = [
            (x, y)
            for y in range(top, bottom + 1)
            for x in range(left, right + 1)
            if (x, y) not in self.snake
        ]
        return random.choice(available) if available else None

    def update(self, gameTime):
        super().update(gameTime)

        key = self.screen.getch()
        if key in (ord("q"), 27):
            self.running = False
            return
        if self.game_over:
            if key in (ord("r"), ord("R")):
                self._reset()
            return
        if not self.snake:
            return

        new_direction = self.DIRECTIONS.get(key)
        if new_direction and new_direction != (-self.direction[0], -self.direction[1]):
            self.direction = new_direction

        self.elapsed += gameTime.elapsedGameTime.total_seconds()
        if self.elapsed < self.move_interval:
            return

        self.elapsed %= self.move_interval
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)
        left, right, top, bottom = self._board_bounds()
        eating = new_head == self.food

        if (
            new_head[0] < left
            or new_head[0] > right
            or new_head[1] < top
            or new_head[1] > bottom
            or new_head in (self.snake if eating else self.snake[:-1])
        ):
            self.game_over = True
            return

        self.snake.insert(0, new_head)
        if eating:
            self.score += 1
            self.food = self._new_food()
            if self.food is None:
                self.game_over = True
                self.won = True
        else:
            self.snake.pop()

    def draw(self, spriteBatch):
        self.screen.erase()
        height, width = self.screen.getmaxyx()
        if width < 24 or height < 10:
            self.screen.addstr(0, 0, "Resize terminal to at least 24x10."[: width - 1])
            self.screen.refresh()
            return

        header = f"SNAKE  Score: {self.score}  Arrows: move  Q: quit"
        self.screen.addstr(0, 0, header[: width - 1])
        top, bottom = 2, height - 2
        right = width - 2
        for x in range(right + 1):
            self.screen.addch(top, x, "-")
            self.screen.addch(bottom, x, "-")
        for y in range(top, bottom + 1):
            self.screen.addch(y, 0, "|")
            self.screen.addch(y, right, "|")

        if self.food:
            self.screen.addch(self.food[1], self.food[0], "*")
        for index, (x, y) in enumerate(self.snake):
            self.screen.addch(y, x, "@" if index == 0 else "o")

        if self.game_over:
            message = (
                "You win! Press R to restart or Q to quit."
                if self.won
                else "Game over! Press R to restart or Q to quit."
            )
            self.screen.addstr(height - 1, 0, message[: width - 1])
        self.screen.refresh()


if __name__ == "__main__":
    game = SnakeGame()
    try:
        while game.running:
            game.update(game.gameTime)
            game.draw(game.spriteBatch)
            time.sleep(1 / 60)
    finally:
        game.gameWindow.close()
