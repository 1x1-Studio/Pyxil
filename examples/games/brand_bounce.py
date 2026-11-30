"""A Pyxil logo screensaver-style bouncing game."""

import time
from pathlib import Path

import pyxil
from pyxil.framework.graphics import Texture2D
from pyxil.framework.vector2 import Vector2


class BrandBounce(pyxil.framework.Game):
    """Bounce the Pyxil brand logo around the game window."""

    def initialize(self):
        self.graphicsDevice.clear_color = (1.0, 1.0, 1.0, 1.0)
        asset_path = Path(__file__).resolve().parents[1] / "assets" / "brand.png"
        self.logo = Texture2D.from_file(self.graphicsDevice, asset_path)
        self.max_logo_width = 360.0
        self.x = 0.0
        self.y = 0.0
        self.velocity_x = 240.0
        self.velocity_y = 170.0
        self._update_logo_size()
        self.x = (self.graphicsDevice.viewport.width - self.logo_size.x) / 2
        self.y = (self.graphicsDevice.viewport.height - self.logo_size.y) / 2

    def _update_logo_size(self):
        viewport = self.graphicsDevice.viewport
        scale = min(
            self.max_logo_width / self.logo.width,
            viewport.width / self.logo.width,
            viewport.height / self.logo.height,
        )
        self.logo_size = Vector2(
            self.logo.width * scale,
            self.logo.height * scale,
        )
        self.x = min(self.x, max(0.0, viewport.width - self.logo_size.x))
        self.y = min(self.y, max(0.0, viewport.height - self.logo_size.y))

    def update(self, gameTime):
        super().update(gameTime)
        if not self.running:
            return

        self._update_logo_size()
        elapsed = gameTime.elapsedGameTime.total_seconds()
        viewport = self.graphicsDevice.viewport
        max_x = max(0.0, viewport.width - self.logo_size.x)
        max_y = max(0.0, viewport.height - self.logo_size.y)

        self.x += self.velocity_x * elapsed
        self.y += self.velocity_y * elapsed

        if self.x <= 0.0 and self.velocity_x < 0.0:
            self.x = 0.0
            self.velocity_x = abs(self.velocity_x)
        elif self.x >= max_x and self.velocity_x > 0.0:
            self.x = max_x
            self.velocity_x = -abs(self.velocity_x)

        if self.y <= 0.0 and self.velocity_y < 0.0:
            self.y = 0.0
            self.velocity_y = abs(self.velocity_y)
        elif self.y >= max_y and self.velocity_y > 0.0:
            self.y = max_y
            self.velocity_y = -abs(self.velocity_y)

    def draw(self, spriteBatch):
        spriteBatch.begin()
        try:
            spriteBatch.draw(
                self.logo,
                Vector2(self.x, self.y),
                self.logo_size,
            )
        finally:
            spriteBatch.end()
        super().draw(spriteBatch)


if __name__ == "__main__":
    game = BrandBounce()
    try:
        while game.running:
            game.update(game.gameTime)
            game.draw(game.spriteBatch)
            time.sleep(1 / 60)
    finally:
        game.logo.close()
        game.gameWindow.close()
