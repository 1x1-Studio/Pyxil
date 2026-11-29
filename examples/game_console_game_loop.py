import pyxil


class Game1(pyxil.framework.Game):
    def __init__(self):
        super().__init__(console=True)

    def initialize(self):
        # Initialize game objects and variables here
        self.running = True
        return super().initialize()

    def update(self, gameTime):
        # Update game logic here
        self.key = self.gameWindow.get_stdscr().getkey()

        if self.key == chr(27):
            self.gameWindow.close()
            self.running = False
        return super().update(gameTime)

    def draw(self, spriteBatch):
        # Render game objects here
        self.gameWindow.get_stdscr().clear()
        self.gameWindow.get_stdscr().echochar(self.key)
        return super().draw(spriteBatch)


if __name__ == "__main__":
    game = Game1()

    while game.running:
        game.update(game.gameTime)
        game.draw(game.spriteBatch)