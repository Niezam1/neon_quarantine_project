from pathlib import Path

import pygame


class AssetManager:
    # Loads and manages images, sound effects, and background music.

    def __init__(self):
        self.root = Path(__file__).resolve().parent.parent / "assets"
        self.image_dir = self.root / "images"
        self.sound_dir = self.root / "sounds"

        self.images = {}
        self.sounds = {}
        self.audio_available = False
        self.muted = False

        self._load_images()
        self._initialise_audio()

    def _load_image(self, key, filename, size=None):
        path = self.image_dir / filename
        try:
            image = pygame.image.load(str(path)).convert_alpha()
            if size is not None:
                image = pygame.transform.smoothscale(image, size)
            self.images[key] = image
        except (pygame.error, FileNotFoundError):
            self.images[key] = None

    def _load_images(self):
        self._load_image("background_menu", "background_menu.png", (1200, 700))
        self._load_image("background_game", "background_game.png", (1200, 700))
        self._load_image("doctor", "doctor.png", (96, 96))
        self._load_image("infected", "infected.png", (96, 96))
        self._load_image("civilian", "civilian.png", (96, 96))
        self._load_image("robot", "robot.png", (96, 96))
        self._load_image("medicine", "medicine.png", (96, 96))
        self._load_image("ferry", "ferry.png", (180, 70))
        self._load_image("icon", "icon.png", (64, 64))

    def _initialise_audio(self):
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)

            sound_files = {
                "click": "click.wav",
                "select": "select.wav",
                "invalid": "invalid.wav",
                "pause": "pause.wav",
                "restart": "restart.wav",
                "ferry": "ferry.wav",
                "arrive": "arrive.wav",
                "win": "win.wav",
                "lose": "lose.wav",
            }

            for key, filename in sound_files.items():
                sound = pygame.mixer.Sound(str(self.sound_dir / filename))
                sound.set_volume(0.45)
                self.sounds[key] = sound

            self.audio_available = True
        except (pygame.error, FileNotFoundError):
            self.audio_available = False
            self.sounds = {}

    def get_image(self, key):
        # Return an image, or None when the asset could not be loaded.
        return self.images.get(key)

    def play(self, key):
        # Play one sound effect unless audio is muted or unavailable.
        if self.audio_available and not self.muted:
            sound = self.sounds.get(key)
            if sound is not None:
                sound.play()

    def play_music(self):
        # Start the looping background track.
        if not self.audio_available:
            return

        try:
            pygame.mixer.music.load(str(self.sound_dir / "background_music.wav"))
            pygame.mixer.music.set_volume(0.22)
            pygame.mixer.music.play(-1)
            if self.muted:
                pygame.mixer.music.pause()
        except (pygame.error, FileNotFoundError):
            pass

    def toggle_mute(self):
        # Toggle all game audio and return True when audio is enabled.
        self.muted = not self.muted

        if self.audio_available:
            if self.muted:
                pygame.mixer.music.pause()
                pygame.mixer.stop()
            else:
                pygame.mixer.music.unpause()
                self.play("click")

        return not self.muted
