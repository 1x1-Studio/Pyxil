import pyxil.framework as framework


class Game1(framework.Game):
    def __init__(self):
        super().__init__(console=True)

    def initialize(self):
        self.running = True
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