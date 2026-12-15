"""Independent gap heights with optional variable spacing."""
import random
import main as game


class RandomFlight(game.Flight):
    def __init__(self, seed=None, variable_spacing=False):
        super().__init__()
        self.rng = random.Random(seed)
        self.variable_spacing = variable_spacing
        # Replace all default pipes, including the first.
        self.gates = [[344, self.rng.randint(135, game.H - 135)]]
        for _ in range(3):
            self.add_gate()

    def add_gate(self):
        # Flight.__init__ calls this before the custom layout exists.
        if not hasattr(self, "rng"):
            return super().add_gate()
        x, _ = self.gates[-1]
        spacing = self.rng.randint(230, 330) if self.variable_spacing else 266
        center = self.rng.randint(135, game.H - 135)
        self.gates.append([x + spacing, center])
