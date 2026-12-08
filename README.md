# Pyxil

A 2D game framework for Python, inspired by Microsoft XNA.

## Overview

Pyxil brings the familiar XNA programming model to Python: you subclass `Game`, override `initialize`, `update` and `draw`, and render with a `SpriteBatch`.

- XNA-style `Game`, `GameTime`, `GameWindow`, `GraphicsDevice`, `SpriteBatch`, `Texture2D` and `Vector2`
- Textured sprites with scaling, tinting and alpha blending
- Filled rectangles
- Frame timing through `gameTime`
- Console mode, based on `curses`, for ASCII games

Pyxil is in **alpha**, so the API may change between versions. It is not a port of XNA and does not implement the whole XNA API.

## Installation

Pyxil requires Python 3.10 or newer.

```bash
pip install pyxil-framework
```

On Windows, also install `windows-curses`. It is needed even for graphical games:

```bash
pip install windows-curses
```

To install from source:

```bash
git clone https://github.com/1x1-Studio/Pyxil.git
cd Pyxil
pip install -e .
```

## Stack and Dependencies

### Runtime Dependencies

| Stack | Description |
|---|---|
| [GLFW](https://www.glfw.org/) (`glfw`) | Window creation, OpenGL context and window events |
| OpenGL 2.1 (`PyOpenGL`) | 2D rendering through the compatibility pipeline |
| [Pillow](https://python-pillow.org/) | Image loading for textures |
| `curses` (`windows-curses` on Windows) | Console mode |

Graphical games need a desktop environment and a driver that supports OpenGL 2.1.

### Build Dependencies

The package is built with [Hatchling](https://hatch.pypa.io/):

```bash
pip install build
python -m build
```

To check which GLFW installation is being used:

```python
import glfw
print(glfw.__file__)
```

## Basic Usage

This game moves a square across the window:

```python
from pyxil.framework import Game, Vector2


class Game1(Game):
    def initialize(self):
        self.graphicsDevice.clear_color = (0.39, 0.58, 0.93, 1.0)
        self.x = 0.0

    def update(self, gameTime):
        # Call the base method first: it processes events,
        # clears the screen and advances gameTime.
        super().update(gameTime)

        self.x += 200 * gameTime.elapsedGameTime.total_seconds()
        self.x %= 840  # default window width

    def draw(self, spriteBatch):
        spriteBatch.begin()
        spriteBatch.draw_rectangle(Vector2(self.x, 100), Vector2(64, 64))
        spriteBatch.end()

        # Call the base method last: it presents the frame.
        super().draw(spriteBatch)


if __name__ == "__main__":
    game = Game1()

    while game.running:
        game.update(game.gameTime)
        game.draw(game.spriteBatch)
```

`initialize` is called at the end of `Game.__init__`. Create your game's state and resources there.

### Textures

```python
from pathlib import Path

from pyxil.framework.graphics import Texture2D

# In initialize()
path = Path(__file__).parent / "assets" / "player.png"
self.player = Texture2D.from_file(self.graphicsDevice, path)

# In draw(), between begin() and end()
spriteBatch.draw(self.player, Vector2(100, 100))                    # original size
spriteBatch.draw(self.player, Vector2(200, 100), Vector2(64, 64))   # scaled
spriteBatch.draw(self.player, Vector2(300, 100),
                 color=(1.0, 0.5, 0.5, 1.0))                        # tinted
```

Coordinates are in framebuffer pixels, with the origin at the top-left corner. Colors are RGBA values from `0.0` to `1.0`.

### Console Mode

```python
from pyxil.framework import Game


class ConsoleGame(Game):
    def __init__(self):
        super().__init__(console=True)

    def initialize(self):
        self.screen = self.gameWindow.get_stdscr()
        self.screen.timeout(0)  # non-blocking input

    def update(self, gameTime):
        super().update(gameTime)
        if self.screen.getch() == ord("q"):
            self.running = False

    def draw(self, spriteBatch):  # spriteBatch is None in console mode
        self.screen.erase()
        self.screen.addstr(0, 0, "Press Q to quit")
        self.screen.refresh()


if __name__ == "__main__":
    import time

    game = ConsoleGame()
    try:
        while game.running:
            game.update(game.gameTime)
            game.draw(game.spriteBatch)
            time.sleep(1 / 60)
    finally:
        game.gameWindow.close()  # restores the terminal
```

### Frame Rate

You control the game loop. `targetElapsedGameTime` (1/60 s by default) does not limit the frame rate: it only determines `gameTime.isRunningSlowly`. Graphical games use vertical sync by default. In console mode, add your own delay, as shown above.

## Documentation

| Class | Import from | Purpose |
|---|---|---|
| `Game` | `pyxil.framework` | Base class for your game |
| `GameTime` | `pyxil.framework` | Total and elapsed game time |
| `GameWindow` | `pyxil.framework` | Graphical window |
| `GameConsole` | `pyxil.framework` | Terminal screen |
| `Vector2` | `pyxil.framework` | Read-only 2D position or size |
| `GraphicsDevice` | `pyxil.framework.graphics` | Window, OpenGL context, clear color and viewport |
| `PresentationParameters` | `pyxil.framework.graphics` | Graphics device settings |
| `Viewport` | `pyxil.framework.graphics` | Rendering area |
| `SpriteBatch` | `pyxil.framework.graphics` | Sprite and rectangle drawing |
| `Texture2D` | `pyxil.framework.graphics` | Image stored as an OpenGL texture |

More resources:

- [API pages](https://github.com/1x1-Studio/Pyxil/tree/main/docs/api)
- [Examples](https://github.com/1x1-Studio/Pyxil/tree/main/examples), including a bouncing logo and an ASCII Snake game

## Support and Contributions

Report bugs and suggest features in [GitHub Issues](https://github.com/1x1-Studio/Pyxil/issues).

To contribute:

1. Fork the repository and create a branch.
2. Install the project with `pip install -e .`
3. Make your changes and run the tests with `python -m unittest discover tests`
4. Open a pull request describing the change.

## License

Pyxil is released under the [MIT License](https://github.com/1x1-Studio/Pyxil/blob/main/LICENSE), Copyright (c) 2026 1x1 Studio.
