from classes.entity import Entity


class Character(Entity):
    # A human or robotic entity that may operate the ferry.

    def __init__(
        self,
        name,
        colour,
        symbol,
        can_operate_ferry,
        side="left",
    ):
        super().__init__(name, colour, symbol, side)
        self.can_operate_ferry = can_operate_ferry

    def get_type_text(self):
        return "Ferry operator" if self.can_operate_ferry else "Passenger"
