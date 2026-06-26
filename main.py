import math
import sys

import pygame

from classes.asset_manager import AssetManager
from classes.button import Button
from classes.character import Character
from classes.ferry import Ferry
from classes.item import Item
from classes.resource_manager import ResourceManager
from classes.rule_manager import RuleManager
from settings import (
    BACKGROUND_COLOUR,
    BATTERY_COST_PER_CROSSING,
    CIVILIAN_COLOUR,
    CYAN,
    DARK_GREY,
    DOCTOR_COLOUR,
    FPS,
    GREEN,
    INFECTED_COLOUR,
    LEFT_BANK_COLOUR,
    MAX_INFECTION,
    MEDICINE_COLOUR,
    RED,
    RIGHT_BANK_COLOUR,
    RIVER_COLOUR,
    RIVER_LEFT,
    RIVER_RIGHT,
    ROBOT_COLOUR,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    STARTING_BATTERY,
    TIME_LIMIT,
    WHITE,
    YELLOW,
)
from translations import TRANSLATIONS


class GameManager:
    # Coordinates menus, gameplay, rules, resources, and scoring.

    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        self.assets = AssetManager()
        window_icon = self.assets.get_image("icon")
        if window_icon is not None:
            pygame.display.set_icon(window_icon)
        self.assets.play_music()

        self.title_font = pygame.font.Font(None, 58)
        self.heading_font = pygame.font.Font(None, 38)
        self.normal_font = pygame.font.Font(None, 30)
        self.entity_font = pygame.font.Font(None, 23)
        self.small_font = pygame.font.Font(None, 20)
        self.tiny_font = pygame.font.Font(None, 17)

        self.language = "en"
        self.screen_state = "menu"
        self.paused = False
        self.game_won = False
        self.game_over = False
        self.game_over_reason_key = ""
        self.final_score = 0
        self.final_stars = 0

        # Drives decorative effects such as river currents and warning lamps.
        self.visual_time = 0.0

        self.entities = self.create_entities()
        self.ferry = Ferry()
        self.rule_manager = RuleManager()
        self.resource_manager = ResourceManager()

        self.crossing_count = 0
        self.invalid_attempts = 0
        self.status_message = self.t("status_select_prompt")

        self.menu_buttons = [
            Button(425, 285, 350, 58, "start"),
            Button(425, 360, 350, 58, "instructions"),
            Button(425, 435, 350, 58, "language"),
            Button(425, 510, 350, 58, "exit"),
        ]
        self.back_button = Button(40, 610, 190, 52, "back")

        self.position_entities()
        self.update_window_caption()

    def t(self, key, **kwargs):
        # Return translated text and apply optional formatting.

        text = TRANSLATIONS[self.language].get(key, key)
        return text.format(**kwargs) if kwargs else text

    def update_window_caption(self):
        pygame.display.set_caption(self.t("game_title"))

    def create_entities(self):
        return [
            Character("Doctor", DOCTOR_COLOUR, "D", True),
            Character("Infected", INFECTED_COLOUR, "I", False),
            Character("Civilian", CIVILIAN_COLOUR, "C", True),
            Character("Robot", ROBOT_COLOUR, "R", True),
            Item("Medicine", MEDICINE_COLOUR, "+"),
        ]

    def entity_name(self, entity):
        return self.t(entity.name.lower())

    def entity_type(self, entity):
        if isinstance(entity, Item):
            return self.t("medical_resource")
        if entity.can_operate_ferry:
            return self.t("ferry_operator")
        return self.t("passenger")

    def toggle_language(self):
        self.language = "ms" if self.language == "en" else "en"
        self.update_window_caption()

    def toggle_sound(self):
        # Mute or restore music and sound effects.
        enabled = self.assets.toggle_mute()
        if self.screen_state == "playing":
            key = "status_sound_on" if enabled else "status_sound_off"
            self.status_message = self.t(key)

    def start_game(self):
        self.restart_level(play_sound=False)
        self.screen_state = "playing"

    def return_to_menu(self):
        self.screen_state = "menu"
        self.paused = False

    def position_entities(self):
        left_positions = [
            (25, 225),
            (155, 225),
            (285, 225),
            (90, 360),
            (230, 360),
        ]
        right_positions = [
            (795, 225),
            (925, 225),
            (1055, 225),
            (860, 360),
            (995, 360),
        ]

        left_entities = [
            entity
            for entity in self.entities
            if entity.side == "left" and not entity.on_ferry
        ]
        right_entities = [
            entity
            for entity in self.entities
            if entity.side == "right" and not entity.on_ferry
        ]

        for entity, position in zip(left_entities, left_positions):
            entity.set_position(*position)

        for entity, position in zip(right_entities, right_positions):
            entity.set_position(*position)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                continue

            if event.type == pygame.KEYDOWN and event.key == pygame.K_v:
                self.toggle_sound()
                continue

            if self.screen_state == "menu":
                self.handle_menu_event(event)
            elif self.screen_state == "instructions":
                self.handle_instructions_event(event)
            elif self.screen_state == "playing":
                self.handle_game_event(event)

    def handle_menu_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_s:
                self.handle_menu_action("start")
            elif event.key == pygame.K_i:
                self.handle_menu_action("instructions")
            elif event.key == pygame.K_l:
                self.handle_menu_action("language")
            elif event.key == pygame.K_ESCAPE:
                self.running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.menu_buttons:
                if button.is_clicked(event.pos):
                    self.handle_menu_action(button.action)
                    break

    def handle_menu_action(self, action):
        self.assets.play("click")
        if action == "start":
            self.start_game()
        elif action == "instructions":
            self.screen_state = "instructions"
        elif action == "language":
            self.toggle_language()
        elif action == "exit":
            self.running = False

    def handle_instructions_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_m, pygame.K_BACKSPACE):
                self.screen_state = "menu"

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_button.is_clicked(event.pos):
                self.assets.play("click")
                self.screen_state = "menu"

    def handle_game_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_m):
                self.return_to_menu()

            elif event.key == pygame.K_r:
                self.restart_level()

            elif (
                event.key == pygame.K_p
                and not self.game_won
                and not self.game_over
            ):
                self.paused = not self.paused
                self.assets.play("pause")

            elif (
                event.key == pygame.K_RETURN
                and not self.paused
                and not self.game_won
                and not self.game_over
            ):
                self.attempt_crossing()

        elif (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and not self.paused
            and not self.game_won
            and not self.game_over
        ):
            self.handle_entity_click(event.pos)

    def handle_entity_click(self, mouse_position):
        if self.ferry.moving:
            self.status_message = self.t("status_wait")
            return

        for entity in self.entities:
            if entity.on_ferry or not entity.is_clicked(mouse_position):
                continue

            display_name = self.entity_name(entity)

            if entity.side != self.ferry.side:
                self.status_message = self.t(
                    "status_other_bank",
                    name=display_name,
                )
                return

            selected_count = sum(item.selected for item in self.entities)

            if not entity.selected and selected_count >= 2:
                self.status_message = self.t("status_capacity")
                return

            entity.toggle_selected()
            self.assets.play("select")
            key = "status_selected" if entity.selected else "status_deselected"
            self.status_message = self.t(key, name=display_name)
            return

    def register_invalid(self, message):
        # Record an invalid attempt and provide immediate audio feedback.
        self.invalid_attempts += 1
        self.status_message = message
        self.assets.play("invalid")

    def get_selected_entities(self):
        return [entity for entity in self.entities if entity.selected]

    def attempt_crossing(self):
        if self.ferry.moving:
            return

        selected_entities = self.get_selected_entities()

        if not 1 <= len(selected_entities) <= 2:
            self.register_invalid(self.t("status_one_two"))
            return

        operator_present = any(
            getattr(entity, "can_operate_ferry", False)
            for entity in selected_entities
        )

        if not operator_present:
            self.register_invalid(self.t("status_operator"))
            return

        safe, rule_key, unsafe_side = (
            self.rule_manager.validate_projected_crossing(
                self.entities,
                selected_entities,
                self.ferry.side,
            )
        )

        if not safe:
            self.register_invalid(
                self.t(rule_key, side=self.t(unsafe_side))
            )
            return

        if not self.resource_manager.can_afford_crossing():
            self.trigger_game_over("status_low_battery")
            return

        loaded, load_code = self.ferry.load_passengers(selected_entities)

        if not loaded:
            load_messages = {
                "moving": "status_wait",
                "capacity": "status_one_two",
                "wrong_side": "status_other_bank",
                "operator": "status_operator",
            }
            message_key = load_messages.get(load_code, "status_one_two")
            if message_key == "status_other_bank":
                self.status_message = self.t(
                    message_key,
                    name=self.entity_name(selected_entities[0]),
                )
            else:
                self.status_message = self.t(message_key)
            self.invalid_attempts += 1
            self.assets.play("invalid")
            return

        started, _ = self.ferry.start_crossing()
        if not started:
            self.register_invalid(self.t("status_one_two"))
            return

        self.resource_manager.consume_battery()
        self.assets.play("ferry")
        self.crossing_count += 1
        self.position_entities()

        passenger_names = ", ".join(
            self.entity_name(entity)
            for entity in selected_entities
        )
        self.status_message = self.t(
            "status_crossing",
            number=self.crossing_count,
            names=passenger_names,
            cost=BATTERY_COST_PER_CROSSING,
        )

    def check_win(self):
        all_entities_safe = all(
            entity.side == "right"
            for entity in self.entities
        )
        nobody_on_ferry = all(
            not entity.on_ferry
            for entity in self.entities
        )

        if all_entities_safe and nobody_on_ferry:
            self.game_won = True
            self.paused = False
            self.status_message = self.t("status_all_safe")
            self.final_score = self.calculate_score()
            self.final_stars = self.calculate_stars(self.final_score)
            self.assets.play("win")

    def trigger_game_over(self, reason_key):
        if self.game_over or self.game_won:
            return

        self.game_over = True
        self.paused = False
        self.game_over_reason_key = reason_key
        self.status_message = self.t("status_failed")
        self.assets.play("lose")

        for entity in self.entities:
            entity.selected = False

    def calculate_score(self):
        # Calculate Score

        time_points = int(self.resource_manager.time_remaining * 8)
        battery_points = int(self.resource_manager.battery * 5)
        health_points = int(
            (MAX_INFECTION - self.resource_manager.infection_level) * 4
        )
        efficiency_points = max(
            0,
            500 - max(0, self.crossing_count - 7) * 80,
        )
        mistake_penalty = self.invalid_attempts * 100

        return max(
            0,
            500
            + time_points
            + battery_points
            + health_points
            + efficiency_points
            - mistake_penalty,
        )

    @staticmethod
    def calculate_stars(score):
        if score >= 1900:
            return 3
        if score >= 1300:
            return 2
        return 1

    def restart_level(self, play_sound=True):
        for entity in self.entities:
            entity.side = "left"
            entity.selected = False
            entity.on_ferry = False

        self.ferry.reset()
        self.resource_manager.reset()

        self.crossing_count = 0
        self.invalid_attempts = 0
        self.paused = False
        self.game_won = False
        self.game_over = False
        self.game_over_reason_key = ""
        self.final_score = 0
        self.final_stars = 0
        self.status_message = self.t("status_restarted")
        self.position_entities()
        if play_sound:
            self.assets.play("restart")

    def update(self, delta_time):
        if self.screen_state != "playing":
            return

        # Decorative animations keep moving independently of puzzle logic.
        self.visual_time += delta_time

        if self.paused or self.game_won or self.game_over:
            return

        ferry_arrived = self.ferry.update(delta_time)
        self.resource_manager.update(
            delta_time,
            self.entities,
            self.ferry,
        )

        if ferry_arrived:
            self.position_entities()
            self.check_win()

            if not self.game_won:
                self.assets.play("arrive")
                self.status_message = self.t(
                    "status_arrived",
                    side=self.t(self.ferry.side),
                )

        if not self.game_won:
            failure_key = self.resource_manager.get_failure_reason_key()
            if failure_key:
                self.trigger_game_over(failure_key)
            elif self.calculate_score() <= 0:
                self.trigger_game_over("failure_score")

    def draw_text(self, text, font, colour, x, y, centre=False):
        text_surface = font.render(text, True, colour)
        text_rect = text_surface.get_rect()
        text_rect.center = (x, y) if centre else text_rect.center
        if not centre:
            text_rect.topleft = (x, y)
        self.screen.blit(text_surface, text_rect)

    def draw_wrapped_text(
        self,
        text,
        font,
        colour,
        x,
        y,
        max_width,
        line_gap=4,
    ):
        # Draw text within a maximum width and return the next y position.

        words = text.split()
        lines = []
        current_line = ""

        for word in words:
            test_line = word if not current_line else f"{current_line} {word}"
            if font.size(test_line)[0] <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word

        if current_line:
            lines.append(current_line)

        line_height = font.get_linesize()
        for line in lines:
            self.draw_text(line, font, colour, x, y)
            y += line_height + line_gap

        return y

    def draw_panel(self, rect, border_colour=CYAN, fill_colour=DARK_GREY):
        pygame.draw.rect(self.screen, fill_colour, rect, border_radius=14)
        pygame.draw.rect(
            self.screen,
            border_colour,
            rect,
            width=3,
            border_radius=14,
        )

    def draw_menu_background(self):
        background = self.assets.get_image("background_menu")
        if background is not None:
            self.screen.blit(background, (0, 0))
        else:
            self.screen.fill(BACKGROUND_COLOUR)

        # Dark veil improves menu readability over the image.
        veil = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        veil.fill((0, 0, 12, 70))
        self.screen.blit(veil, (0, 0))

    def draw_menu(self):
        self.draw_menu_background()

        self.draw_text(
            self.t("game_title"),
            self.title_font,
            CYAN,
            SCREEN_WIDTH // 2,
            105,
            centre=True,
        )
        self.draw_text(
            self.t("subtitle"),
            self.normal_font,
            WHITE,
            SCREEN_WIDTH // 2,
            155,
            centre=True,
        )

        panel_rect = pygame.Rect(385, 235, 430, 380)
        self.draw_panel(panel_rect)

        labels = {
            "start": self.t("start_game"),
            "instructions": self.t("instructions"),
            "language": self.t("language"),
            "exit": self.t("exit"),
        }
        mouse_position = pygame.mouse.get_pos()

        for button in self.menu_buttons:
            button.draw(
                self.screen,
                labels[button.action],
                self.normal_font,
                mouse_position,
            )

        self.draw_text(
            self.t("menu_hint"),
            self.small_font,
            WHITE,
            SCREEN_WIDTH // 2,
            650,
            centre=True,
        )
        audio_key = "sound_off" if self.assets.muted else "sound_on"
        self.draw_text(
            self.t(audio_key),
            self.small_font,
            CYAN,
            1010,
            25,
            centre=False,
        )

    def draw_instructions(self):
        self.draw_menu_background()

        self.draw_text(
            self.t("instructions"),
            self.title_font,
            CYAN,
            SCREEN_WIDTH // 2,
            55,
            centre=True,
        )

        left_panel = pygame.Rect(35, 95, 555, 485)
        right_panel = pygame.Rect(610, 95, 555, 485)
        self.draw_panel(left_panel)
        self.draw_panel(right_panel)

        self.draw_text(
            self.t("story_title"),
            self.heading_font,
            YELLOW,
            65,
            125,
        )
        story_lines = [
            self.t("story_1"),
            self.t("story_2"),
            self.t("story_3"),
        ]
        story_y = 170
        for line in story_lines:
            story_y = self.draw_wrapped_text(
                line,
                self.small_font,
                WHITE,
                65,
                story_y,
                490,
                line_gap=2,
            ) + 8

        self.draw_text(
            self.t("controls_title"),
            self.heading_font,
            YELLOW,
            65,
            305,
        )
        controls = [
            self.t("controls_1"),
            self.t("controls_2"),
            self.t("controls_3"),
        ]
        for index, line in enumerate(controls):
            self.draw_text(line, self.small_font, WHITE, 65, 350 + index * 34)

        self.draw_text(
            self.t("characters_title"),
            self.heading_font,
            YELLOW,
            65,
            455,
        )
        for index in range(1, 6):
            self.draw_text(
                self.t(f"characters_{index}"),
                self.tiny_font,
                WHITE,
                65,
                490 + (index - 1) * 19,
            )

        self.draw_text(
            self.t("rules_title"),
            self.heading_font,
            YELLOW,
            640,
            125,
        )
        for index in range(1, 6):
            self.draw_text(
                self.t(f"rules_{index}"),
                self.small_font,
                WHITE,
                640,
                175 + (index - 1) * 45,
            )

        resource_rect = pygame.Rect(655, 420, 465, 120)
        pygame.draw.rect(
            self.screen,
            (15, 27, 43),
            resource_rect,
            border_radius=10,
        )
        self.draw_text(
            "120 s",
            self.heading_font,
            GREEN,
            735,
            455,
            centre=True,
        )
        self.draw_text(
            "100%",
            self.heading_font,
            CYAN,
            885,
            455,
            centre=True,
        )
        self.draw_text(
            "25%",
            self.heading_font,
            RED,
            1035,
            455,
            centre=True,
        )
        self.draw_text(self.t("time"), self.tiny_font, WHITE, 735, 500, centre=True)
        self.draw_text(self.t("battery"), self.tiny_font, WHITE, 885, 500, centre=True)
        self.draw_text(self.t("infection"), self.tiny_font, WHITE, 1035, 500, centre=True)

        self.back_button.draw(
            self.screen,
            self.t("back"),
            self.normal_font,
            pygame.mouse.get_pos(),
        )

    def draw_animated_river(self):
        # Overlay moving neon currents and particles inside the river.

        river_width = RIVER_RIGHT - RIVER_LEFT
        river_top = 205
        river_bottom = 590
        river_height = river_bottom - river_top

        river_surface = pygame.Surface(
            (river_width, river_height),
            pygame.SRCALPHA,
        )

        # Flowing sine-wave currents.
        for row in range(9):
            base_y = (
                row * 48
                + self.visual_time * (22 + row % 3 * 5)
            ) % (river_height + 50) - 25

            points = []
            for local_x in range(-10, river_width + 11, 10):
                wave_y = math.sin(
                    local_x * 0.045
                    + self.visual_time * 2.2
                    + row * 0.8
                ) * 7
                points.append((local_x, int(base_y + wave_y)))

            colour = (
                35,
                235,
                255,
                78 if row % 2 == 0 else 48,
            )
            pygame.draw.lines(
                river_surface,
                colour,
                False,
                points,
                2,
            )

        # Small glowing particles drift downstream at different speeds.
        for index in range(22):
            speed = 18 + (index % 5) * 7
            local_x = 12 + ((index * 43 + self.visual_time * (8 + index % 3)) % (river_width - 24))
            local_y = (
                index * 67
                + self.visual_time * speed
            ) % (river_height + 24) - 12
            radius = 2 + index % 3
            alpha = 70 + (index % 4) * 25
            pygame.draw.circle(
                river_surface,
                (90, 245, 255, alpha),
                (int(local_x), int(local_y)),
                radius,
            )

        # Soft shimmer travelling across the water.
        shimmer_x = int(
            (math.sin(self.visual_time * 0.8) + 1)
            * 0.5
            * max(1, river_width - 80)
        )
        shimmer = pygame.Surface((80, river_height), pygame.SRCALPHA)
        for offset in range(80):
            alpha = int(26 * (1 - abs(offset - 40) / 40))
            pygame.draw.line(
                shimmer,
                (120, 250, 255, max(0, alpha)),
                (offset, 0),
                (offset, river_height),
            )
        river_surface.blit(shimmer, (shimmer_x, 0))

        self.screen.blit(river_surface, (RIVER_LEFT, river_top))

    def draw_warning_lights(self):
        # Draw pulsing red emergency beacons around the infected zone.

        positions = [
            (62, 118),
            (318, 118),
            (52, 535),
            (378, 535),
        ]

        for index, (x, y) in enumerate(positions):
            pulse = (
                math.sin(self.visual_time * 5.0 + index * math.pi)
                + 1
            ) * 0.5

            glow_radius = int(20 + pulse * 18)
            glow_alpha = int(45 + pulse * 105)
            glow = pygame.Surface(
                (glow_radius * 2, glow_radius * 2),
                pygame.SRCALPHA,
            )
            pygame.draw.circle(
                glow,
                (255, 40, 60, glow_alpha),
                (glow_radius, glow_radius),
                glow_radius,
            )
            self.screen.blit(
                glow,
                (x - glow_radius, y - glow_radius),
            )

            # Dark metal base and bright lamp lens.
            pygame.draw.rect(
                self.screen,
                (24, 25, 33),
                (x - 13, y + 7, 26, 10),
                border_radius=3,
            )
            lamp_colour = (
                255,
                int(45 + pulse * 85),
                int(55 + pulse * 35),
            )
            pygame.draw.circle(self.screen, lamp_colour, (x, y), 9)
            pygame.draw.circle(self.screen, WHITE, (x - 3, y - 3), 2)

            # Brief outward warning rays at the strongest part of the pulse.
            if pulse > 0.68:
                ray_alpha = int((pulse - 0.68) / 0.32 * 150)
                ray_surface = pygame.Surface((70, 70), pygame.SRCALPHA)
                centre = (35, 35)
                for angle in range(0, 360, 45):
                    radians = math.radians(angle)
                    start = (
                        centre[0] + math.cos(radians) * 15,
                        centre[1] + math.sin(radians) * 15,
                    )
                    end = (
                        centre[0] + math.cos(radians) * 27,
                        centre[1] + math.sin(radians) * 27,
                    )
                    pygame.draw.line(
                        ray_surface,
                        (255, 80, 90, ray_alpha),
                        start,
                        end,
                        2,
                    )
                self.screen.blit(ray_surface, (x - 35, y - 35))

    def draw_game_background(self):
        background = self.assets.get_image("background_game")
        if background is not None:
            self.screen.blit(background, (0, 0))
        else:
            self.screen.fill(BACKGROUND_COLOUR)
            pygame.draw.rect(
                self.screen,
                LEFT_BANK_COLOUR,
                (0, 0, RIVER_LEFT, SCREEN_HEIGHT),
            )
            pygame.draw.rect(
                self.screen,
                RIVER_COLOUR,
                (RIVER_LEFT, 0, RIVER_RIGHT - RIVER_LEFT, SCREEN_HEIGHT),
            )
            pygame.draw.rect(
                self.screen,
                RIGHT_BANK_COLOUR,
                (RIVER_RIGHT, 0, SCREEN_WIDTH - RIVER_RIGHT, SCREEN_HEIGHT),
            )

        # Animated effects are layered over either the image or fallback scene.
        self.draw_animated_river()

        pygame.draw.rect(
            self.screen,
            RED,
            (45, 125, 290, 50),
            border_radius=8,
        )
        self.draw_text(
            self.t("infected_city"),
            self.normal_font,
            WHITE,
            190,
            150,
            centre=True,
        )

        pygame.draw.rect(
            self.screen,
            GREEN,
            (855, 125, 290, 50),
            border_radius=8,
        )
        self.draw_text(
            self.t("quarantine_zone"),
            self.normal_font,
            BACKGROUND_COLOUR,
            1000,
            150,
            centre=True,
        )

        self.draw_warning_lights()

    def draw_bar(
        self,
        label,
        value,
        maximum,
        x,
        y,
        width,
        fill_colour,
        display_text,
    ):
        height = 18
        value = max(0.0, min(maximum, value))
        ratio = value / maximum if maximum > 0 else 0

        self.draw_text(label, self.tiny_font, WHITE, x, y - 18)
        label_width = self.tiny_font.size(display_text)[0]
        self.draw_text(
            display_text,
            self.tiny_font,
            WHITE,
            x + width - label_width,
            y - 18,
        )

        pygame.draw.rect(
            self.screen,
            DARK_GREY,
            (x, y, width, height),
            border_radius=7,
        )

        fill_width = int(width * ratio)
        if fill_width > 0:
            pygame.draw.rect(
                self.screen,
                fill_colour,
                (x, y, fill_width, height),
                border_radius=7,
            )

        pygame.draw.rect(
            self.screen,
            WHITE,
            (x, y, width, height),
            width=2,
            border_radius=7,
        )

    def draw_resource_hud(self):
        timer = self.resource_manager.time_remaining
        battery = self.resource_manager.battery
        infection = self.resource_manager.infection_level

        timer_colour = GREEN if timer > 40 else YELLOW if timer > 15 else RED
        battery_colour = (
            GREEN
            if battery > 40
            else YELLOW
            if battery >= BATTERY_COST_PER_CROSSING
            else RED
        )
        infection_colour = (
            GREEN if infection < 50 else YELLOW if infection < 80 else RED
        )

        self.draw_bar(
            self.t("time"),
            timer,
            TIME_LIMIT,
            25,
            88,
            375,
            timer_colour,
            f"{math.ceil(timer)} s",
        )
        self.draw_bar(
            self.t("infection"),
            infection,
            MAX_INFECTION,
            800,
            88,
            375,
            infection_colour,
            f"{infection:.1f}%",
        )
        self.draw_bar(
            self.t("battery"),
            battery,
            STARTING_BATTERY,
            455,
            270,
            290,
            battery_colour,
            f"{battery:.0f}%",
        )

        self.draw_text(
            self.t(self.resource_manager.infection_status_key),
            self.tiny_font,
            infection_colour,
            987,
            114,
            centre=True,
        )

    def draw_rules_panel(self):
        panel_rect = pygame.Rect(445, 90, 310, 145)
        self.draw_panel(panel_rect)

        self.draw_text(
            self.t("mission_rules"),
            self.entity_font,
            CYAN,
            panel_rect.centerx,
            panel_rect.top + 20,
            centre=True,
        )

        for index in range(1, 6):
            self.draw_text(
                self.t(f"hud_rule_{index}"),
                self.tiny_font,
                WHITE,
                panel_rect.left + 13,
                panel_rect.top + 42 + (index - 1) * 19,
            )

    def draw_entities(self):
        for entity in self.entities:
            if not entity.on_ferry:
                entity.draw(
                    self.screen,
                    self.entity_font,
                    self.tiny_font,
                    display_name=self.entity_name(entity),
                    display_type=self.entity_type(entity),
                    sprite=self.assets.get_image(entity.name.lower()),
                )

    def draw_game_interface(self):
        self.draw_text(
            self.t("game_title"),
            self.title_font,
            CYAN,
            SCREEN_WIDTH // 2,
            40,
            centre=True,
        )
        counter_text = (
            f"{self.t('crossings')}: {self.crossing_count}   |   "
            f"{self.t('invalid_attempts')}: {self.invalid_attempts}   |   "
            f"{self.t('score')}: {self.calculate_score()}"
        )
        self.draw_text(
            counter_text,
            self.small_font,
            WHITE,
            25,
            195,
        )
        audio_key = "sound_off" if self.assets.muted else "sound_on"
        self.draw_text(
            self.t(audio_key),
            self.tiny_font,
            CYAN,
            1045,
            195,
        )
        self.draw_text(
            self.status_message,
            self.normal_font,
            YELLOW,
            SCREEN_WIDTH // 2,
            610,
            centre=True,
        )
        self.draw_text(
            self.t("controls_game"),
            self.small_font,
            WHITE,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 25,
            centre=True,
        )

    def draw_overlay(self):
        overlay = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA,
        )
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))

    def draw_pause_screen(self):
        self.draw_overlay()
        self.draw_text(
            self.t("game_paused"),
            self.title_font,
            YELLOW,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2 - 35,
            centre=True,
        )
        self.draw_text(
            self.t("paused_detail"),
            self.normal_font,
            WHITE,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 15,
            centre=True,
        )
        self.draw_text(
            self.t("resume_hint"),
            self.small_font,
            WHITE,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 55,
            centre=True,
        )

    def draw_result_panel(self, title, title_colour, message):
        self.draw_overlay()
        panel_rect = pygame.Rect(285, 145, 630, 415)
        self.draw_panel(panel_rect, title_colour)

        score = self.final_score if self.game_won else self.calculate_score()
        stars = self.final_stars if self.game_won else self.calculate_stars(score)

        self.draw_text(
            title,
            self.title_font,
            title_colour,
            SCREEN_WIDTH // 2,
            200,
            centre=True,
        )
        self.draw_text(
            message,
            self.small_font,
            WHITE,
            SCREEN_WIDTH // 2,
            255,
            centre=True,
        )
        self.draw_text(
            f"{self.t('final_score')}: {score}",
            self.heading_font,
            CYAN,
            SCREEN_WIDTH // 2,
            305,
            centre=True,
        )
        self.draw_text(
            f"{self.t('star_rating')}: {stars}/3",
            self.normal_font,
            YELLOW,
            SCREEN_WIDTH // 2,
            342,
            centre=True,
        )
        self.draw_text(
            f"{self.t('time_remaining')}: "
            f"{math.ceil(self.resource_manager.time_remaining)} s",
            self.normal_font,
            WHITE,
            SCREEN_WIDTH // 2,
            390,
            centre=True,
        )
        self.draw_text(
            f"{self.t('battery_remaining')}: "
            f"{self.resource_manager.battery:.0f}%",
            self.normal_font,
            WHITE,
            SCREEN_WIDTH // 2,
            425,
            centre=True,
        )
        self.draw_text(
            f"{self.t('infection_level')}: "
            f"{self.resource_manager.infection_level:.1f}%",
            self.normal_font,
            WHITE,
            SCREEN_WIDTH // 2,
            460,
            centre=True,
        )
        self.draw_text(
            self.t("score_breakdown"),
            self.tiny_font,
            WHITE,
            SCREEN_WIDTH // 2,
            500,
            centre=True,
        )
        self.draw_text(
            self.t("restart_menu_hint"),
            self.small_font,
            WHITE,
            SCREEN_WIDTH // 2,
            535,
            centre=True,
        )

    def draw_game(self):
        self.draw_game_background()
        self.draw_rules_panel()
        self.draw_resource_hud()
        self.draw_entities()
        self.ferry.draw(
            self.screen,
            self.entity_font,
            self.small_font,
            ferry_label=self.t("ferry"),
            ferry_image=self.assets.get_image("ferry"),
            passenger_images=self.assets.images,
        )
        self.draw_game_interface()

        if self.paused:
            self.draw_pause_screen()
        elif self.game_won:
            self.draw_result_panel(
                self.t("mission_complete"),
                GREEN,
                self.t("complete_message"),
            )
        elif self.game_over:
            self.draw_result_panel(
                self.t("mission_failed"),
                RED,
                self.t(self.game_over_reason_key),
            )

    def draw(self):
        if self.screen_state == "menu":
            self.draw_menu()
        elif self.screen_state == "instructions":
            self.draw_instructions()
        else:
            self.draw_game()

        pygame.display.flip()

    def run(self):
        while self.running:
            delta_time = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(delta_time)
            self.draw()

        pygame.quit()
        sys.exit()


def main():
    game = GameManager()
    game.run()


if __name__ == "__main__":
    main()
