MODE_NAMES = {
    "test": "Speed Test",
    "drill": "Weak Key Drill",
    "falling": "Falling Words",
    "race": "Road Race",
}


class Scene:
    def __init__(self, app):
        self.app = app

    def handle(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass
