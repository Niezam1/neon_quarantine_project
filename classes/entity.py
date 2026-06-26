import math

import pygame

from settings import (
    ENTITY_HEIGHT,
    ENTITY_WIDTH,
    SPRITE_SIZE,
    WHITE,
    YELLOW,
)


class Entity:
    # Base class for movable characters and items.

    # Entities are rendered as free-standing transparent sprites rather than
    # rectangular cards. The rectangle is retained only as an invisible hitbox
    # for mouse selection and positioning.

    def __init__(self, name, colour, symbol, side="left"):
        self.name = name
        self.colour = colour
        self.symbol = symbol
        self.side = side
        self.selected = False
        self.on_ferry = False

        # Invisible interaction area. Nothing rectangular is drawn.
        self.rect = pygame.Rect(0, 0, ENTITY_WIDTH, ENTITY_HEIGHT)

    def set_position(self, x, y):
        self.rect.topleft = (x, y)

    def move_to_side(self, new_side):
        self.side = new_side
        self.on_ferry = False

    def toggle_selected(self):
        self.selected = not self.selected

    def is_clicked(self, mouse_position):
        # Return True when the invisible entity hitbox is clicked.
        return self.rect.collidepoint(mouse_position)

    def get_type_text(self):
        return "Entity"

    def _sprite_rect(self, sprite, vertical_offset=0):
        # Return the centred sprite rectangle inside the invisible hitbox.
        return sprite.get_rect(
            center=(
                self.rect.centerx,
                self.rect.top + (SPRITE_SIZE // 2) + 3 + vertical_offset,
            )
        )

    def _draw_shadow(self, screen, vertical_offset=0):
        # Draw a soft ground shadow below the entity.
        shadow = pygame.Surface((76, 22), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 105), shadow.get_rect())
        shadow_rect = shadow.get_rect(
            center=(
                self.rect.centerx,
                self.rect.top + SPRITE_SIZE - 2 + vertical_offset,
            )
        )
        screen.blit(shadow, shadow_rect)

    def _draw_selection_glow(self, screen, vertical_offset=0):
        # Draw a pulsing glow around a selected entity.
        pulse = (math.sin(pygame.time.get_ticks() * 0.008) + 1.0) / 2.0
        glow_size = SPRITE_SIZE + 24
        glow = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
        centre = glow_size // 2

        # Soft coloured glow using the entity's role colour.
        alpha = int(45 + pulse * 35)
        pygame.draw.circle(
            glow,
            (*self.colour, alpha),
            (centre, centre),
            centre - 2,
        )
        pygame.draw.circle(
            glow,
            (*YELLOW, 210),
            (centre, centre),
            centre - 4,
            width=3,
        )

        glow_rect = glow.get_rect(
            center=(
                self.rect.centerx,
                self.rect.top + (SPRITE_SIZE // 2) + 3 + vertical_offset,
            )
        )
        screen.blit(glow, glow_rect)

    def _draw_fallback_sprite(self, screen, name_font, vertical_offset=0):
        # Draw a simple circular entity if its PNG asset is missing.
        centre = (
            self.rect.centerx,
            self.rect.top + (SPRITE_SIZE // 2) + 3 + vertical_offset,
        )
        radius = (SPRITE_SIZE // 2) - 8

        pygame.draw.circle(screen, (10, 18, 31), centre, radius + 4)
        pygame.draw.circle(screen, self.colour, centre, radius)
        pygame.draw.circle(screen, WHITE, centre, radius, width=2)

        symbol_surface = name_font.render(self.symbol, True, WHITE)
        screen.blit(symbol_surface, symbol_surface.get_rect(center=centre))

    def _draw_name(self, screen, name_font, display_name, vertical_offset=0):
        # Draw a readable name label without a surrounding card or box.
        text_y = self.rect.top + SPRITE_SIZE + 13 + vertical_offset

        # Small text shadow improves readability on either riverbank.
        shadow_surface = name_font.render(display_name, True, (0, 0, 0))
        shadow_rect = shadow_surface.get_rect(
            center=(self.rect.centerx + 2, text_y + 2)
        )
        screen.blit(shadow_surface, shadow_rect)

        name_surface = name_font.render(display_name, True, WHITE)
        name_rect = name_surface.get_rect(center=(self.rect.centerx, text_y))
        screen.blit(name_surface, name_rect)

    def draw(
        self,
        screen,
        name_font,
        info_font=None,
        display_name=None,
        display_type=None,
        sprite=None,
    ):

        display_name = display_name or self.name

        # Selected entities rise slightly to make the interaction feel lively.
        vertical_offset = -6 if self.selected else 0

        self._draw_shadow(screen, vertical_offset)

        if self.selected:
            self._draw_selection_glow(screen, vertical_offset)

        if sprite is not None:
            sprite_rect = self._sprite_rect(sprite, vertical_offset)
            screen.blit(sprite, sprite_rect)
        else:
            self._draw_fallback_sprite(screen, name_font, vertical_offset)

        self._draw_name(
            screen,
            name_font,
            display_name,
            vertical_offset,
        )
