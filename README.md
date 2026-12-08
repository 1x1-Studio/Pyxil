
# Pyxil
A powerful framework for creating desktop games with Python.

## Overview

Lorem ipsum dolor sit amet consectetur adipiscing elit. Amet consectetur adipiscing elit quisque faucibus ex sapien. Quisque faucibus ex sapien vitae pellentesque sem placerat. Vitae pellentesque sem placerat in id cursus mi.

## Stack and Dependencies

### Dev Dependencies
Lorem ipsum dolor sit amet consectetur adipiscing elit. Consectetur adipiscing elit quisque faucibus ex sapien vitae. Ex sapien vitae pellentesque sem placerat in id. Placerat in id cursus mi pretium tellus duis. Pretium tellus duis convallis tempus leo eu aenean.

| Stack | Description |
|---|---|
| GLFW | ... |
| OpenGL | ... |

### Build Dependencies

Lorem ipsum dolor sit amet consectetur adipiscing elit. Amet consectetur adipiscing elit quisque faucibus ex sapien.

Lorem ipsum dolor sit:

```python
import glfw
print(glfw.__file__)
```

Lorem ipsum dolor sit amet consectetur adipiscing elit. Amet consectetur adipiscing elit quisque faucibus ex sapien.

## Basic Usage

Lorem ipsum dolor sit amet consectetur adipiscing elit. Quisque faucibus ex sapien vitae pellentesque sem placerat. In id cursus mi pretium tellus duis convallis. Tempus leo eu aenean sed diam urna tempor. Pulvinar vivamus fringilla lacus nec metus bibendum egestas. Iaculis massa nisl malesuada lacinia integer nunc posuere. Ut hendrerit semper vel class aptent taciti sociosqu. Ad litora torquent per conubia nostra inceptos himenaeos.

```python
import pyxil.framework as framework


class Game1(framework.Game):
    def __init__(self):
        super().__init__()

    def initialize(self):
        return super().initialize()

    def update(self, gameTime: None):
        return super().update(gameTime)

    def draw(self, spriteBatch: None):
        return super().draw(spriteBatch)


if __name__ == "__main__":
    game = Game1()

    while game.running:
        game.update(game.gameTime)
        game.draw(game.spriteBatch)
```

## Documentation

Lorem ipsum dolor sit amet consectetur adipiscing elit. Sit amet consectetur adipiscing elit quisque faucibus ex. Adipiscing elit quisque faucibus ex sapien vitae pellentesque.

## Support and Contributions

Lorem ipsum dolor sit amet consectetur adipiscing elit. Dolor sit amet consectetur adipiscing elit quisque faucibus.
