from classes.entity import Entity


class Item(Entity):
    # A movable resource that cannot operate the ferry.

    def __init__(self, name, colour, symbol, side="left"):
        super().__init__(name, colour, symbol, side)
        self.requires_carrier = True

    def get_type_text(self):
        return "Medical resource"
