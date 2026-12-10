from .target import Target

class Environment:
    def __init__(self):
        self.target = Target()

    def update(self, t):
        return self.target.position(t)
