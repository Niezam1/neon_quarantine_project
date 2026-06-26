import pygame

from settings import (
    CYAN,
    DARK_GREY,
    FERRY_HEIGHT,
    FERRY_LEFT_X,
    FERRY_RIGHT_X,
    FERRY_SPEED,
    FERRY_WIDTH,
    FERRY_Y,
    WHITE,
    YELLOW,
)


class Ferry:
    # Controls passengers, ferry position, and smooth movement.

    def __init__(self):
        self.x = float(FERRY_LEFT_X)
        self.rect = pygame.Rect(
            FERRY_LEFT_X,
            FERRY_Y,
            FERRY_WIDTH,
            FERRY_HEIGHT,
        )
        self.side = "left"
        self.passengers = []
        self.moving = False
        self.target_x = float(FERRY_LEFT_X)

    def load_passengers(self, selected_entities):
        if self.moving:
            return False, "moving"
        if not 1 <= len(selected_entities) <= 2:
            return False, "capacity"

        for entity in selected_entities:
            if entity.side != self.side or entity.on_ferry:
                return False, "wrong_side"

        operator_present = any(
            getattr(entity, "can_operate_ferry", False)
            for entity in selected_entities
        )
        if not operator_present:
            return False, "operator"

        self.passengers = list(selected_entities)
        for entity in self.passengers:
            entity.selected = False
            entity.on_ferry = True
        return True, ""

    def start_crossing(self):
        if not self.passengers:
            return False, "empty"

        self.target_x = float(
            FERRY_RIGHT_X if self.side == "left" else FERRY_LEFT_X
        )
        self.moving = True
        return True, ""

    def update(self, delta_time):
        if not self.moving:
            return False

        distance = self.target_x - self.x
        movement_amount = FERRY_SPEED * delta_time

        if abs(distance) <= movement_amount:
            self.x = self.target_x
            self.rect.x = round(self.x)
            self.moving = False
            self.side = "right" if self.side == "left" else "left"

            for passenger in self.passengers:
                passenger.move_to_side(self.side)

            self.passengers.clear()
            return True

        self.x += movement_amount if distance > 0 else -movement_amount
        self.rect.x = round(self.x)
        return False

    def reset(self):
        self.x = float(FERRY_LEFT_X)
        self.rect.topleft = (FERRY_LEFT_X, FERRY_Y)
        self.side = "left"
        self.passengers.clear()
        self.moving = False
        self.target_x = float(FERRY_LEFT_X)

    def draw(
        self,
        screen,
        name_font,
        small_font,
        ferry_label="FERRY",
        ferry_image=None,
        passenger_images=None,
    ):
        if ferry_image is not None:
            screen.blit(ferry_image, self.rect)
        else:
            pygame.draw.rect(screen, YELLOW, self.rect, border_radius=20)
            pygame.draw.rect(
                screen,
                WHITE,
                self.rect,
                width=3,
                border_radius=20,
            )

        # Small label remains readable even when the ferry image is used.
        label_surface = small_font.render(ferry_label, True, WHITE)
        label_bg = label_surface.get_rect(
            center=(self.rect.centerx, self.rect.bottom - 10)
        ).inflate(12, 5)
        pygame.draw.rect(screen, DARK_GREY, label_bg, border_radius=6)
        screen.blit(label_surface, label_surface.get_rect(center=label_bg.center))

        if self.passengers:
            spacing = self.rect.width // (len(self.passengers) + 1)

            for index, passenger in enumerate(self.passengers, start=1):
                centre = (
                    self.rect.left + spacing * index,
                    self.rect.top + 21,
                )
                image = None
                if passenger_images:
                    image = passenger_images.get(passenger.name.lower())

                pygame.draw.circle(screen, (18, 30, 45), centre, 18)
                pygame.draw.circle(screen, CYAN, centre, 18, width=2)

                if image is not None:
                    icon = pygame.transform.smoothscale(image, (32, 32))
                    screen.blit(icon, icon.get_rect(center=centre))
                else:
                    symbol_surface = small_font.render(
                        passenger.symbol,
                        True,
                        WHITE,
                    )
                    screen.blit(
                        symbol_surface,
                        symbol_surface.get_rect(center=centre),
                    )
