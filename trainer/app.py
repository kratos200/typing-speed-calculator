import pygame

from .stats import History
from .ui import HEIGHT, WIDTH


class App:
    def __init__(self, history=None):
        pygame.init()
        pygame.key.set_repeat(400, 35)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Typing Speed Calculator")
        self.clock = pygame.time.Clock()
        self.history = history or History()
        self.running = True
        self.scene = None
        self.show_menu()

    def switch(self, scene):
        self.scene = scene

    def show_menu(self):
        from .scenes.menu import MenuScene
        self.switch(MenuScene(self))

    def quit(self):
        self.running = False

    def step(self, events, dt):
        for event in events:
            if event.type == pygame.QUIT:
                self.quit()
                return
            self.scene.handle(event)
        self.scene.update(dt)
        self.scene.draw(self.screen)

    def run(self):
        pygame.key.start_text_input()
        while self.running:
            dt = self.clock.tick(60) / 1000
            self.step(pygame.event.get(), dt)
            pygame.display.flip()
        pygame.quit()
