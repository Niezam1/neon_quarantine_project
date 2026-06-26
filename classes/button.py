import pygame

from settings import CYAN, DARK_GREY, WHITE, YELLOW


class Button:
    # Reusable mouse-friendly button for menus and overlays.

    def __init__(self, x, y, width, height, action):
        self.rect = pygame.Rect(x, y, width, height)
        self.action = action

    def is_clicked(self, position):
        return self.rect.collidepoint(position)

    def draw(self, screen, text, font, mouse_position):
        hovered = self.rect.collidepoint(mouse_position)
        fill_colour = CYAN if hovered else DARK_GREY
        text_colour = DARK_GREY if hovered else WHITE
        border_colour = YELLOW if hovered else CYAN

        pygame.draw.rect(
            screen,
            fill_colour,
            self.rect,
            border_radius=12,
        )
        pygame.draw.rect(
            screen,
            border_colour,
            self.rect,
            width=3,
            border_radius=12,
        )

        surface = font.render(text, True, text_colour)
        screen.blit(surface, surface.get_rect(center=self.rect.center))
