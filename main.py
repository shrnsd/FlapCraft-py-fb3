#!/usr/bin/env python3
"""
FlapCraft (Flappy Bird Studio) — Single-File Responsive Python Edition
Features:
  - Automatic responsive viewport adjustment on any window/screen resize
  - Custom character image upload (file dialog OR drag-and-drop onto window)
  - Frame masks (Original, Circle, Rounded), zoom/crop, size, pitch tilt, wings overlay
  - 4 built-in procedural character presets
  - 5 world themes + Auto Day-Night Cycle, 5 pipe styles, 6 flap trail effects
  - 4 difficulty presets, moving pipes, fine-tuned physics sliders
  - Synthesized procedural audio (no external WAV/MP3 files required)
  - Delta-time physics, parallax scenery, particles, screen shake, metallic medals
  - Automatic persistent settings & high score saving (flapcraft_save.json)
"""

import array
import json
import math
import os
import random
import sys
from pathlib import Path

import pygame

try:
    from PIL import Image, ImageDraw, ImageOps
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import tkinter as tk
    from tkinter import filedialog
    HAS_TK = True
except ImportError:
    HAS_TK = False


# =============================================================================
# CONSTANTS & DEFAULTS
# =============================================================================

APP_TITLE = "FlapCraft Studio"
WORLD_H = 640
GROUND_H = 96
PLAY_H = WORLD_H - GROUND_H
MIN_WORLD_W = 320
SAVE_PATH = Path(__file__).resolve().parent / "flapcraft_save.json"

DIFFICULTY_PRESETS = {
    "chill": {
        "label": "Chill",
        "gravity": 1050.0,
        "flap": -355.0,
        "speed": 175.0,
        "gap": 182.0,
        "moving_pipes": False,
    },
    "classic": {
        "label": "Classic",
        "gravity": 1380.0,
        "flap": -410.0,
        "speed": 215.0,
        "gap": 152.0,
        "moving_pipes": False,
    },
    "turbo": {
        "label": "Turbo",
        "gravity": 1620.0,
        "flap": -450.0,
        "speed": 270.0,
        "gap": 140.0,
        "moving_pipes": False,
    },
    "nightmare": {
        "label": "Nightmare",
        "gravity": 1820.0,
        "flap": -485.0,
        "speed": 310.0,
        "gap": 124.0,
        "moving_pipes": True,
    },
}

DEFAULT_SETTINGS = {
    "best_score": 0,
    "preset_char": "classic",      # classic | cyber | astro | phoenix
    "custom_image_path": "",
    "use_custom_image": False,
    "mask_mode": "circle",         # original | circle | rounded
    "char_zoom": 1.15,             # 0.8 .. 2.5
    "char_size": 44,               # 28 .. 64
    "pitch_tilt": True,
    "wings_overlay": True,
    "theme": "day",                # day | sunset | neon | candy | forest | auto
    "pipe_style": "classic",       # classic | neon | candy | stone | gold
    "trail": "feathers",           # none | feathers | sparkles | rainbow | rings | smoke
    "difficulty": "classic",
    "moving_pipes": False,
    "gravity": 1380.0,
    "flap": -410.0,
    "speed": 215.0,
    "gap": 152.0,
    "muted": False,
    "screen_shake": True,
}

THEMES = {
    "day": {
        "label": "Day",
        "sky_top": (74, 178, 245),
        "sky_bot": (190, 236, 255),
        "sun": (255, 238, 150),
        "cloud": (255, 255, 255, 215),
        "hill_far": (118, 198, 156),
        "hill_near": (80, 172, 118),
        "city": (146, 204, 224),
        "ground_top": (115, 206, 78),
        "ground_stripe": (92, 176, 58),
        "ground_dirt": (218, 202, 146),
        "stars": 0.0,
        "hud_text": (255, 255, 255),
    },
    "sunset": {
        "label": "Sunset",
        "sky_top": (78, 42, 118),
        "sky_bot": (255, 142, 92),
        "sun": (255, 206, 112),
        "cloud": (255, 196, 168, 185),
        "hill_far": (122, 64, 108),
        "hill_near": (82, 42, 82),
        "city": (98, 52, 96),
        "ground_top": (198, 106, 78),
        "ground_stripe": (166, 82, 60),
        "ground_dirt": (110, 62, 66),
        "stars": 0.35,
        "hud_text": (255, 246, 232),
    },
    "neon": {
        "label": "Neon",
        "sky_top": (10, 12, 34),
        "sky_bot": (44, 18, 76),
        "sun": (255, 62, 165),
        "cloud": (110, 64, 180, 95),
        "hill_far": (32, 20, 74),
        "hill_near": (20, 14, 52),
        "city": (48, 28, 104),
        "ground_top": (0, 232, 224),
        "ground_stripe": (220, 48, 200),
        "ground_dirt": (18, 16, 38),
        "stars": 1.0,
        "hud_text": (220, 252, 255),
    },
    "candy": {
        "label": "Candy",
        "sky_top": (255, 166, 208),
        "sky_bot": (255, 236, 245),
        "sun": (255, 250, 192),
        "cloud": (255, 255, 255, 230),
        "hill_far": (224, 152, 224),
        "hill_near": (245, 130, 184),
        "city": (238, 178, 222),
        "ground_top": (132, 224, 212),
        "ground_stripe": (98, 200, 188),
        "ground_dirt": (246, 212, 198),
        "stars": 0.0,
        "hud_text": (255, 255, 255),
    },
    "forest": {
        "label": "Forest",
        "sky_top": (48, 96, 108),
        "sky_bot": (152, 208, 186),
        "sun": (242, 244, 196),
        "cloud": (224, 244, 236, 170),
        "hill_far": (52, 114, 96),
        "hill_near": (32, 86, 68),
        "city": (44, 98, 86),
        "ground_top": (82, 156, 74),
        "ground_stripe": (60, 128, 56),
        "ground_dirt": (94, 72, 54),
        "stars": 0.1,
        "hud_text": (246, 255, 246),
    },
}

THEME_ORDER = ["day", "sunset", "neon", "candy", "forest", "auto"]
PIPE_STYLES = [
    ("classic", "Classic"),
    ("neon", "Neon"),
    ("candy", "Candy"),
    ("stone", "Stone"),
    ("gold", "Gold"),
]
TRAIL_STYLES = [
    ("none", "None"),
    ("feathers", "Feathers"),
    ("sparkles", "Sparkles"),
    ("rainbow", "Rainbow"),
    ("rings", "Rings"),
    ("smoke", "Smoke"),
]
CHAR_PRESETS = [
    ("classic", "Classic"),
    ("cyber", "Cyber"),
    ("astro", "Astro"),
    ("phoenix", "Phoenix"),
]
MASK_MODES = [
    ("original", "Original"),
    ("circle", "Circle"),
    ("rounded", "Rounded"),
]


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    t = clamp(t, 0.0, 1.0)
    if len(c1) == 4 or len(c2) == 4:
        a1 = c1[3] if len(c1) == 4 else 255
        a2 = c2[3] if len(c2) == 4 else 255
        return (
            int(clamp(lerp(c1[0], c2[0], t), 0, 255)),
            int(clamp(lerp(c1[1], c2[1], t), 0, 255)),
            int(clamp(lerp(c1[2], c2[2], t), 0, 255)),
            int(clamp(lerp(a1, a2, t), 0, 255)),
        )
    return (
        int(clamp(lerp(c1[0], c2[0], t), 0, 255)),
        int(clamp(lerp(c1[1], c2[1], t), 0, 255)),
        int(clamp(lerp(c1[2], c2[2], t), 0, 255)),
    )


def get_blended_theme(theme_key, cycle_time):
    if theme_key != "auto":
        return THEMES[theme_key]
    stops = [THEMES["day"], THEMES["sunset"], THEMES["neon"], THEMES["forest"]]
    pos = (cycle_time * 0.04) % len(stops)
    idx = int(pos)
    nxt = (idx + 1) % len(stops)
    frac = pos - idx
    # Smoothstep
    frac = frac * frac * (3.0 - 2.0 * frac)
    a, b = stops[idx], stops[nxt]
    out = {"label": "Auto"}
    for k in ("sky_top", "sky_bot", "sun", "cloud", "hill_far", "hill_near",
              "city", "ground_top", "ground_stripe", "ground_dirt", "hud_text"):
        out[k] = lerp_color(a[k], b[k], frac)
    out["stars"] = lerp(a["stars"], b["stars"], frac)
    return out


def pil_to_surface(pil_img):
    rgba = pil_img.convert("RGBA")
    raw = rgba.tobytes()
    loader = getattr(pygame.image, "frombytes", pygame.image.fromstring)
    return loader(raw, rgba.size, "RGBA").convert_alpha()


# =============================================================================
# PROCEDURAL SOUND SYNTHESIZER (ZERO EXTERNAL AUDIO FILES)
# =============================================================================

class SoundEngine:
    def __init__(self):
        self.enabled = False
        self.muted = False
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
            init_info = pygame.mixer.get_init()
            if init_info:
                self.sample_rate, _, self.channels = init_info
                self.enabled = True
                self._build_sounds()
        except Exception:
            self.enabled = False

    def _make_sound(self, samples):
        buf = array.array("h")
        if self.channels == 2:
            for s in samples:
                val = int(clamp(s, -1.0, 1.0) * 32767)
                buf.append(val)
                buf.append(val)
        else:
            for s in samples:
                buf.append(int(clamp(s, -1.0, 1.0) * 32767))
        return pygame.mixer.Sound(buffer=buf)

    def _build_sounds(self):
        sr = self.sample_rate

        # Flap: crisp upward pitch sweep + soft air puff
        n = int(sr * 0.11)
        flap_s = []
        phase = 0.0
        for i in range(n):
            t = i / n
            freq = lerp(290.0, 620.0, t ** 0.7)
            phase += 2.0 * math.pi * freq / sr
            env = math.sin(math.pi * t) * (1.0 - 0.35 * t)
            sample = (0.45 * math.sin(phase) + 0.12 * math.sin(phase * 2.0)) * env * 0.45
            flap_s.append(sample)
        self.sounds["flap"] = self._make_sound(flap_s)

        # Score: classic cheerful two-note arcade chime
        n = int(sr * 0.24)
        score_s = []
        phase = 0.0
        for i in range(n):
            t = i / n
            freq = 880.0 if t < 0.36 else 1318.5
            phase += 2.0 * math.pi * freq / sr
            local_t = (t / 0.36) if t < 0.36 else ((t - 0.36) / 0.64)
            env = math.exp(-4.5 * local_t) * min(1.0, local_t * 30.0)
            sample = (0.65 * math.sin(phase) + 0.2 * math.sin(phase * 2.0)) * env * 0.42
            score_s.append(sample)
        self.sounds["score"] = self._make_sound(score_s)

        # Hit / Crash: low punch + short filtered noise burst
        n = int(sr * 0.26)
        hit_s = []
        phase = 0.0
        rng = random.Random(42)
        for i in range(n):
            t = i / n
            freq = lerp(170.0, 46.0, t ** 0.6)
            phase += 2.0 * math.pi * freq / sr
            env = math.exp(-7.0 * t)
            noise = rng.uniform(-1.0, 1.0) * math.exp(-14.0 * t)
            sample = (0.55 * math.sin(phase) + 0.45 * noise) * env * 0.65
            hit_s.append(sample)
        self.sounds["hit"] = self._make_sound(hit_s)

        # New Best / Medal Fanfare: ascending triad arpeggio
        n = int(sr * 0.42)
        best_s = []
        notes = [523.25, 659.25, 783.99, 1046.5]
        phase = 0.0
        for i in range(n):
            t = i / n
            idx = min(3, int(t * 4.0))
            local_t = (t * 4.0) - idx
            freq = notes[idx]
            phase += 2.0 * math.pi * freq / sr
            env = math.exp(-3.2 * local_t) * min(1.0, local_t * 25.0)
            best_s.append(math.sin(phase) * env * 0.36)
        self.sounds["best"] = self._make_sound(best_s)

        # UI Click
        n = int(sr * 0.04)
        click_s = []
        for i in range(n):
            t = i / n
            env = math.exp(-16.0 * t)
            click_s.append(math.sin(2.0 * math.pi * 760.0 * i / sr) * env * 0.28)
        self.sounds["click"] = self._make_sound(click_s)

    def play(self, name):
        if self.enabled and not self.muted and name in self.sounds:
            self.sounds[name].play()


# =============================================================================
# CHARACTER SPRITE & CUSTOM IMAGE PROCESSOR
# =============================================================================

class CharacterRenderer:
    def __init__(self):
        self.raw_pil = None
        self.raw_pg = None
        self.cached_custom = None
        self.cache_key = None
        self.status_msg = ""

    def load_custom_image(self, path_str):
        if not path_str or not os.path.isfile(path_str):
            self.status_msg = "Image file not found."
            return False
        try:
            if HAS_PIL:
                img = Image.open(path_str)
                # Handle animated GIFs / EXIF orientation cleanly
                try:
                    img.seek(0)
                except Exception:
                    pass
                img = ImageOps.exif_transpose(img).convert("RGBA")
                self.raw_pil = img
                self.raw_pg = None
            else:
                self.raw_pg = pygame.image.load(path_str).convert_alpha()
                self.raw_pil = None
            self.cache_key = None
            self.status_msg = f"Loaded: {os.path.basename(path_str)}"
            return True
        except Exception as exc:
            self.status_msg = f"Could not load image: {exc}"
            return False

    def clear_custom(self):
        self.raw_pil = None
        self.raw_pg = None
        self.cached_custom = None
        self.cache_key = None
        self.status_msg = ""

    def has_custom(self):
        return self.raw_pil is not None or self.raw_pg is not None

    def _build_custom_surface(self, size, mask_mode, zoom):
        size = int(clamp(size, 24, 128))
        key = (size, mask_mode, round(zoom, 2), id(self.raw_pil), id(self.raw_pg))
        if self.cached_custom is not None and self.cache_key == key:
            return self.cached_custom

        if HAS_PIL and self.raw_pil is not None:
            src = self.raw_pil
            sw, sh = src.size
            resample = getattr(Image, "Resampling", Image).LANCZOS

            if mask_mode == "original":
                # Keep original aspect ratio inside a square canvas scaled by zoom
                aspect = sw / max(1, sh)
                if aspect >= 1.0:
                    tw = int(size * zoom)
                    th = max(1, int(tw / aspect))
                else:
                    th = int(size * zoom)
                    tw = max(1, int(th * aspect))
                resized = src.resize((max(1, tw), max(1, th)), resample)
                canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
                ox = (size - resized.width) // 2
                oy = (size - resized.height) // 2
                canvas.paste(resized, (ox, oy), resized)
                surf = pil_to_surface(canvas)
            else:
                # Center-crop square with zoom
                min_side = min(sw, sh)
                crop_side = max(4, int(min_side / max(0.8, zoom)))
                cx, cy = sw // 2, sh // 2
                left = max(0, cx - crop_side // 2)
                top = max(0, cy - crop_side // 2)
                right = min(sw, left + crop_side)
                bottom = min(sh, top + crop_side)
                cropped = src.crop((left, top, right, bottom)).resize((size, size), resample)

                mask = Image.new("L", (size, size), 0)
                draw = ImageDraw.Draw(mask)
                if mask_mode == "circle":
                    draw.ellipse((1, 1, size - 2, size - 2), fill=255)
                else:
                    rad = max(4, int(size * 0.24))
                    draw.rounded_rectangle((1, 1, size - 2, size - 2), radius=rad, fill=255)

                out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
                out.paste(cropped, (0, 0), mask)
                # Crisp white avatar rim for readability against any background
                rim = ImageDraw.Draw(out)
                if mask_mode == "circle":
                    rim.ellipse((1, 1, size - 2, size - 2), outline=(255, 255, 255, 235), width=2)
                else:
                    rad = max(4, int(size * 0.24))
                    rim.rounded_rectangle((1, 1, size - 2, size - 2), radius=rad, outline=(255, 255, 255, 235), width=2)
                surf = pil_to_surface(out)

        elif self.raw_pg is not None:
            # Pygame-only fallback when Pillow is not installed
            sw, sh = self.raw_pg.get_size()
            scale = (size / max(1, min(sw, sh))) * zoom
            tw, th = max(1, int(sw * scale)), max(1, int(sh * scale))
            scaled = pygame.transform.smoothscale(self.raw_pg, (tw, th))
            surf = pygame.Surface((size, size), pygame.SRCALPHA)
            surf.blit(scaled, ((size - tw) // 2, (size - th) // 2))
            if mask_mode != "original":
                mask_s = pygame.Surface((size, size), pygame.SRCALPHA)
                if mask_mode == "circle":
                    pygame.draw.circle(mask_s, (255, 255, 255, 255), (size // 2, size // 2), size // 2 - 1)
                else:
                    pygame.draw.rect(mask_s, (255, 255, 255, 255), (1, 1, size - 2, size - 2), border_radius=int(size * 0.24))
                surf.blit(mask_s, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        else:
            surf = pygame.Surface((size, size), pygame.SRCALPHA)

        self.cached_custom = surf
        self.cache_key = key
        return surf

    def draw_wings(self, target, cx, cy, size, wing_phase, color=(255, 255, 255)):
        flap_angle = math.sin(wing_phase) * 0.75
        span = size * 0.52
        # Back wing
        pts_back = [
            (cx - size * 0.15, cy - size * 0.05),
            (cx - size * 0.15 - math.cos(flap_angle) * span, cy - math.sin(flap_angle) * span - size * 0.18),
            (cx - size * 0.28, cy + size * 0.16),
        ]
        pygame.draw.polygon(target, (220, 232, 246), pts_back)
        pygame.draw.polygon(target, (48, 56, 74), pts_back, 2)

        # Front wing
        pts_front = [
            (cx - size * 0.04, cy + size * 0.02),
            (cx - size * 0.06 - math.cos(flap_angle + 0.25) * (span * 0.92),
             cy - math.sin(flap_angle + 0.25) * (span * 0.92) - size * 0.08),
            (cx - size * 0.18, cy + size * 0.22),
        ]
        pygame.draw.polygon(target, color, pts_front)
        pygame.draw.polygon(target, (48, 56, 74), pts_front, 2)

    def render_preset(self, preset, size, wing_phase):
        pad = int(size * 0.55)
        w = h = int(size + pad * 2)
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2, h // 2
        r = size * 0.46
        outline = (34, 38, 48)
        wing_y = math.sin(wing_phase) * (r * 0.36)

        if preset == "classic":
            # Tail feathers
            tail = [(cx - r * 1.15, cy - r * 0.18), (cx - r * 0.72, cy), (cx - r * 1.12, cy + r * 0.22)]
            pygame.draw.polygon(surf, (238, 168, 28), tail)
            pygame.draw.polygon(surf, outline, tail, 2)
            # Body
            body_rect = pygame.Rect(cx - r * 1.02, cy - r * 0.88, r * 2.04, r * 1.76)
            pygame.draw.ellipse(surf, (255, 208, 48), body_rect)
            # Soft belly
            belly = pygame.Rect(cx - r * 0.55, cy + r * 0.08, r * 1.3, r * 0.76)
            pygame.draw.ellipse(surf, (255, 244, 196), belly)
            pygame.draw.ellipse(surf, outline, body_rect, 2)
            # Crest
            crest = [(cx - r * 0.25, cy - r * 0.82), (cx + r * 0.04, cy - r * 1.24), (cx + r * 0.28, cy - r * 0.80)]
            pygame.draw.polygon(surf, (236, 74, 62), crest)
            pygame.draw.polygon(surf, outline, crest, 2)
            # Eye
            pygame.draw.circle(surf, (255, 255, 255), (int(cx + r * 0.42), int(cy - r * 0.22)), int(r * 0.34))
            pygame.draw.circle(surf, outline, (int(cx + r * 0.42), int(cy - r * 0.22)), int(r * 0.34), 2)
            pygame.draw.circle(surf, (22, 26, 36), (int(cx + r * 0.54), int(cy - r * 0.20)), int(r * 0.16))
            pygame.draw.circle(surf, (255, 255, 255), (int(cx + r * 0.59), int(cy - r * 0.27)), max(1, int(r * 0.06)))
            # Beak
            beak = [(cx + r * 0.76, cy - r * 0.04), (cx + r * 1.36, cy + r * 0.14), (cx + r * 0.72, cy + r * 0.34)]
            pygame.draw.polygon(surf, (255, 114, 42), beak)
            pygame.draw.polygon(surf, outline, beak, 2)
            # Flapping wing
            w_rect = pygame.Rect(cx - r * 0.62, cy - r * 0.15 + wing_y, r * 0.92, r * 0.64)
            pygame.draw.ellipse(surf, (255, 242, 168), w_rect)
            pygame.draw.ellipse(surf, outline, w_rect, 2)

        elif preset == "cyber":
            # Thruster flame
            flame_len = r * (0.75 + 0.35 * abs(math.sin(wing_phase)))
            flame = [(cx - r * 0.9, cy - r * 0.22), (cx - r * 0.9 - flame_len, cy), (cx - r * 0.9, cy + r * 0.22)]
            pygame.draw.polygon(surf, (0, 240, 255), flame)
            # Sleek chassis
            body = pygame.Rect(cx - r * 1.0, cy - r * 0.78, r * 2.0, r * 1.56)
            pygame.draw.rect(surf, (44, 54, 78), body, border_radius=int(r * 0.65))
            pygame.draw.rect(surf, (0, 224, 245), body, 2, border_radius=int(r * 0.65))
            # Glowing visor
            visor = pygame.Rect(cx + r * 0.05, cy - r * 0.42, r * 0.85, r * 0.54)
            pygame.draw.rect(surf, (0, 248, 232), visor, border_radius=int(r * 0.22))
            pygame.draw.rect(surf, (210, 255, 255), (visor.x + 4, visor.y + 3, visor.w - 10, 4), border_radius=2)
            # Wing fin
            fin = [(cx - r * 0.45, cy + r * 0.05), (cx - r * 0.95, cy + r * 0.62 + wing_y), (cx + r * 0.15, cy + r * 0.35)]
            pygame.draw.polygon(surf, (255, 60, 172), fin)
            pygame.draw.polygon(surf, outline, fin, 2)

        elif preset == "astro":
            # Jetpack flame
            jet = [(cx - r * 0.85, cy + r * 0.25), (cx - r * 1.35, cy + r * 0.52 + wing_y * 0.5), (cx - r * 0.62, cy + r * 0.62)]
            pygame.draw.polygon(surf, (255, 168, 52), jet)
            # Cat ears inside helmet
            pygame.draw.polygon(surf, (250, 174, 96), [(cx - r * 0.42, cy - r * 0.12), (cx - r * 0.54, cy - r * 0.68), (cx - r * 0.06, cy - r * 0.34)])
            pygame.draw.polygon(surf, (250, 174, 96), [(cx + r * 0.04, cy - r * 0.34), (cx + r * 0.44, cy - r * 0.68), (cx + r * 0.42, cy - r * 0.12)])
            # Cat head
            pygame.draw.circle(surf, (252, 186, 112), (int(cx), int(cy + r * 0.08)), int(r * 0.66))
            # Eyes & nose
            pygame.draw.circle(surf, (30, 34, 44), (int(cx - r * 0.14), int(cy + r * 0.02)), max(2, int(r * 0.11)))
            pygame.draw.circle(surf, (30, 34, 44), (int(cx + r * 0.30), int(cy + r * 0.02)), max(2, int(r * 0.11)))
            pygame.draw.circle(surf, (240, 110, 130), (int(cx + r * 0.10), int(cy + r * 0.18)), max(2, int(r * 0.08)))
            # Glass bubble helmet
            pygame.draw.circle(surf, (190, 236, 255, 78), (int(cx), int(cy)), int(r * 0.98))
            pygame.draw.circle(surf, (226, 246, 255), (int(cx), int(cy)), int(r * 0.98), 3)
            pygame.draw.arc(
                surf,
                (255, 255, 255),
                pygame.Rect(cx - r * 0.72, cy - r * 0.72, r * 1.44, r * 1.44),
                math.radians(115),
                math.radians(165),
                3,
            )

        else:  # phoenix
            # Flowing tail ribbons
            t1 = [(cx - r * 0.7, cy), (cx - r * 1.5, cy - r * 0.35 + wing_y * 0.6), (cx - r * 0.9, cy + r * 0.25)]
            t2 = [(cx - r * 0.7, cy + r * 0.12), (cx - r * 1.45, cy + r * 0.45 - wing_y * 0.5), (cx - r * 0.75, cy + r * 0.42)]
            pygame.draw.polygon(surf, (255, 186, 42), t1)
            pygame.draw.polygon(surf, (238, 62, 52), t2)
            # Body
            body = pygame.Rect(cx - r * 0.96, cy - r * 0.82, r * 1.92, r * 1.64)
            pygame.draw.ellipse(surf, (228, 52, 58), body)
            pygame.draw.ellipse(surf, (255, 162, 48), pygame.Rect(cx - r * 0.5, cy, r * 1.25, r * 0.72))
            pygame.draw.ellipse(surf, outline, body, 2)
            # Golden crest
            crest = [(cx - r * 0.4, cy - r * 0.68), (cx - r * 0.1, cy - r * 1.25), (cx + r * 0.28, cy - r * 0.72)]
            pygame.draw.polygon(surf, (255, 206, 56), crest)
            # Fierce eye
            pygame.draw.circle(surf, (255, 248, 178), (int(cx + r * 0.42), int(cy - r * 0.2)), int(r * 0.26))
            pygame.draw.circle(surf, (28, 22, 32), (int(cx + r * 0.48), int(cy - r * 0.2)), int(r * 0.13))
            # Sharp golden beak
            beak = [(cx + r * 0.75, cy - r * 0.12), (cx + r * 1.38, cy + r * 0.08), (cx + r * 0.72, cy + r * 0.28)]
            pygame.draw.polygon(surf, (255, 198, 48), beak)
            pygame.draw.polygon(surf, outline, beak, 2)
            # Flame wing
            wing = [(cx - r * 0.1, cy - r * 0.08), (cx - r * 0.92, cy - r * 0.52 + wing_y * 1.3), (cx - r * 0.35, cy + r * 0.35)]
            pygame.draw.polygon(surf, (255, 134, 40), wing)
            pygame.draw.polygon(surf, (255, 226, 98), wing, 2)

        return surf

    def draw(self, screen, cx, cy, angle_deg, settings, wing_phase):
        size = int(settings["char_size"])
        use_custom = settings["use_custom_image"] and self.has_custom()

        if use_custom:
            pad = int(size * 0.65)
            box = size + pad * 2
            temp = pygame.Surface((box, box), pygame.SRCALPHA)
            if settings["wings_overlay"]:
                self.draw_wings(temp, box // 2, box // 2, size, wing_phase)
            img_surf = self._build_custom_surface(size, settings["mask_mode"], settings["char_zoom"])
            temp.blit(img_surf, (pad, pad))
            sprite = temp
        else:
            sprite = self.render_preset(settings["preset_char"], size, wing_phase)

        rot_angle = -angle_deg if settings["pitch_tilt"] else 0.0
        rotated = pygame.transform.rotozoom(sprite, rot_angle, 1.0)
        rect = rotated.get_rect(center=(int(cx), int(cy)))
        screen.blit(rotated, rect)


# =============================================================================
# GAME ENTITIES: PIPES & PARTICLES
# =============================================================================

class PipePair:
    def __init__(self, x, gap_y, gap_h, width=68, moving=False, score_level=0):
        self.x = float(x)
        self.base_gap_y = float(gap_y)
        self.gap_y = float(gap_y)
        self.gap_h = float(gap_h)
        self.width = float(width)
        self.passed = False
        self.moving = moving
        self.phase = random.uniform(0.0, math.tau)
        self.amp = random.uniform(26.0, min(68.0, 34.0 + score_level * 1.1)) if moving else 0.0
        self.freq = random.uniform(1.4, 2.2) if moving else 0.0

    def update(self, dt, speed, elapsed):
        self.x -= speed * dt
        if self.moving:
            min_y = 64.0 + self.gap_h * 0.5
            max_y = PLAY_H - 64.0 - self.gap_h * 0.5
            offset = math.sin(elapsed * self.freq + self.phase) * self.amp
            self.gap_y = clamp(self.base_gap_y + offset, min_y, max_y)

    def top_rect(self):
        top_h = max(0, int(self.gap_y - self.gap_h * 0.5))
        return pygame.Rect(int(self.x), 0, int(self.width), top_h)

    def bot_rect(self):
        bot_y = int(self.gap_y + self.gap_h * 0.5)
        return pygame.Rect(int(self.x), bot_y, int(self.width), max(0, PLAY_H - bot_y))

    def collides_circle(self, cx, cy, radius):
        for r in (self.top_rect(), self.bot_rect()):
            if r.height <= 0:
                continue
            closest_x = clamp(cx, r.left, r.right)
            closest_y = clamp(cy, r.top, r.bottom)
            dx = cx - closest_x
            dy = cy - closest_y
            if dx * dx + dy * dy < radius * radius:
                return True
        return False


def draw_pipe_segment(surf, rect, is_top, style):
    if rect.height <= 0:
        return
    cap_h = min(26, rect.height)
    cap_over = 5
    cap_rect = pygame.Rect(
        rect.x - cap_over,
        (rect.bottom - cap_h) if is_top else rect.y,
        rect.width + cap_over * 2,
        cap_h,
    )

    if style == "classic":
        body_col, hi_col, sh_col, rim = (74, 198, 72), (144, 240, 118), (44, 146, 48), (34, 62, 34)
    elif style == "neon":
        body_col, hi_col, sh_col, rim = (24, 28, 56), (0, 245, 240), (14, 16, 36), (255, 62, 185)
    elif style == "candy":
        body_col, hi_col, sh_col, rim = (252, 248, 250), (255, 255, 255), (226, 206, 214), (218, 54, 88)
    elif style == "stone":
        body_col, hi_col, sh_col, rim = (138, 144, 152), (182, 188, 196), (92, 98, 108), (54, 58, 66)
    else:  # gold
        body_col, hi_col, sh_col, rim = (224, 174, 48), (255, 232, 134), (168, 118, 22), (96, 64, 14)

    # Shaft
    pygame.draw.rect(surf, body_col, rect)
    pygame.draw.rect(surf, hi_col, (rect.x + 7, rect.y, 10, rect.height))
    pygame.draw.rect(surf, sh_col, (rect.right - 13, rect.y, 13, rect.height))

    # Style-specific surface texture
    if style == "candy":
        clip = surf.get_clip()
        surf.set_clip(rect)
        for y in range(rect.y - rect.width, rect.bottom + rect.width, 28):
            pts = [(rect.x - 4, y), (rect.right + 4, y + 22), (rect.right + 4, y + 34), (rect.x - 4, y + 12)]
            pygame.draw.polygon(surf, (238, 64, 96), pts)
        surf.set_clip(clip)
    elif style == "stone":
        for y in range(rect.y + 18, rect.bottom - 10, 26):
            pygame.draw.line(surf, sh_col, (rect.x + 3, y), (rect.right - 3, y), 2)
            mx = rect.x + (22 if ((y // 26) % 2 == 0) else 44)
            pygame.draw.line(surf, sh_col, (mx, y), (mx, min(rect.bottom, y + 26)), 2)
    elif style == "neon":
        pygame.draw.line(surf, (0, 245, 240), (rect.x + 4, rect.y), (rect.x + 4, rect.bottom), 2)
        pygame.draw.line(surf, (255, 62, 185), (rect.right - 4, rect.y), (rect.right - 4, rect.bottom), 2)

    pygame.draw.rect(surf, rim, rect, 2)

    # Cap
    pygame.draw.rect(surf, body_col, cap_rect, border_radius=4)
    pygame.draw.rect(surf, hi_col, (cap_rect.x + 8, cap_rect.y + 3, 12, cap_rect.height - 6), border_radius=2)
    pygame.draw.rect(surf, sh_col, (cap_rect.right - 14, cap_rect.y + 3, 11, cap_rect.height - 6), border_radius=2)
    pygame.draw.rect(surf, rim, cap_rect, 2, border_radius=4)


class Particle:
    def __init__(self, x, y, vx, vy, life, size, color, kind="dot", gravity=260.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.size = size
        self.color = color
        self.kind = kind
        self.gravity = gravity
        self.rot = random.uniform(0, 360)
        self.vrot = random.uniform(-220, 220)

    def update(self, dt):
        self.life -= dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.rot += self.vrot * dt

    def draw(self, surf):
        if self.life <= 0:
            return
        t = clamp(self.life / self.max_life, 0.0, 1.0)
        alpha = int(255 * t)
        col = (*self.color[:3], alpha)

        if self.kind == "ring":
            r = max(2, int(self.size * (1.8 - t * 1.1)))
            box = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(box, col, (r + 2, r + 2), r, max(1, int(3 * t)))
            surf.blit(box, (int(self.x - r - 2), int(self.y - r - 2)))
        elif self.kind == "sparkle":
            s = max(2, int(self.size * t))
            box = pygame.Surface((s * 2 + 4, s * 2 + 4), pygame.SRCALPHA)
            c = s + 2
            pts = [(c, c - s), (c + s * 0.35, c - s * 0.35), (c + s, c), (c + s * 0.35, c + s * 0.35),
                   (c, c + s), (c - s * 0.35, c + s * 0.35), (c - s, c), (c - s * 0.35, c - s * 0.35)]
            pygame.draw.polygon(box, col, pts)
            surf.blit(box, (int(self.x - c), int(self.y - c)))
        elif self.kind == "feather":
            s = max(3, int(self.size))
            box = pygame.Surface((s * 2 + 4, s + 4), pygame.SRCALPHA)
            pygame.draw.ellipse(box, col, (2, 2, s * 2, s))
            rot = pygame.transform.rotate(box, self.rot)
            surf.blit(rot, rot.get_rect(center=(int(self.x), int(self.y))))
        elif self.kind == "smoke":
            r = max(2, int(self.size * (1.45 - 0.5 * t)))
            box = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(box, (*self.color[:3], int(150 * t)), (r + 1, r + 1), r)
            surf.blit(box, (int(self.x - r - 1), int(self.y - r - 1)))
        else:
            r = max(1, int(self.size * t))
            box = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(box, col, (r + 1, r + 1), r)
            surf.blit(box, (int(self.x - r - 1), int(self.y - r - 1)))


# =============================================================================
# MAIN GAME & CUSTOMIZATION STUDIO
# =============================================================================

class FlapCraftGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(APP_TITLE)

        # Start at a crisp desktop size; freely resizable down to portrait mobile ratios
        self.win_w = 960
        self.win_h = 640
        self.window = pygame.display.set_mode((self.win_w, self.win_h), pygame.RESIZABLE)
        self.clock = pygame.time.Clock()

        # Logical world dimensions (fixed height 640, dynamic responsive width)
        self.world_w = 960
        self.world_surf = pygame.Surface((self.world_w, WORLD_H)).convert()
        self.scale_x = 1.0
        self.scale_y = 1.0
        self.view_rect = pygame.Rect(0, 0, self.win_w, self.win_h)
        self._update_viewport(self.win_w, self.win_h)

        # Fonts
        self.font_xs = pygame.font.SysFont("segoeui,arial,sans-serif", 13)
        self.font_sm = pygame.font.SysFont("segoeui,arial,sans-serif", 15, bold=True)
        self.font_md = pygame.font.SysFont("segoeui,arial,sans-serif", 20, bold=True)
        self.font_lg = pygame.font.SysFont("segoeui,arial,sans-serif", 32, bold=True)
        self.font_xl = pygame.font.SysFont("segoeui,arial,sans-serif", 52, bold=True)

        # Settings & Persistence
        self.settings = dict(DEFAULT_SETTINGS)
        self.audio = SoundEngine()
        self.char_renderer = CharacterRenderer()
        self._load_save()
        self.audio.muted = self.settings["muted"]

        # Scenery caches
        self.stars = [(random.random(), random.uniform(0.04, 0.58), random.uniform(1.0, 2.5), random.uniform(0, 6.28))
                      for _ in range(55)]
        self.clouds = [(random.random(), random.uniform(45, 220), random.uniform(0.6, 1.35), random.uniform(14, 34))
                       for _ in range(8)]
        self.sky_cache = None
        self.sky_cache_key = None

        # Runtime state
        self.state = "MENU"  # MENU | READY | PLAYING | PAUSED | GAME_OVER
        self.studio_open = False
        self.studio_tab = "character"  # character | visuals | physics
        self.active_slider = None
        self.ui_buttons = {}
        self.ui_sliders = {}
        self.mouse_world = (0, 0)

        self.elapsed = 0.0
        self.scroll_x = 0.0
        self.wing_phase = 0.0
        self.shake_timer = 0.0
        self.flash_alpha = 0.0
        self.new_best_this_run = False

        # Player & objects
        self.bird_x = self._calc_bird_x()
        self.bird_y = PLAY_H * 0.45
        self.bird_vy = 0.0
        self.bird_angle = 0.0
        self.score = 0
        self.pipes = []
        self.particles = []
        self.rainbow_trail = []
        self.popups = []  # [x, y, text, life]
        self.trail_accum = 0.0

    # -------------------------------------------------------------------------
    # SAVE / LOAD
    # -------------------------------------------------------------------------
    def _load_save(self):
        if SAVE_PATH.is_file():
            try:
                data = json.loads(SAVE_PATH.read_text(encoding="utf-8"))
                for k in DEFAULT_SETTINGS:
                    if k in data:
                        self.settings[k] = data[k]
            except Exception:
                pass
        if self.settings.get("custom_image_path"):
            ok = self.char_renderer.load_custom_image(self.settings["custom_image_path"])
            if not ok:
                self.settings["use_custom_image"] = False

    def _write_save(self):
        try:
            SAVE_PATH.write_text(json.dumps(self.settings, indent=2), encoding="utf-8")
        except Exception:
            pass

    # -------------------------------------------------------------------------
    # RESPONSIVE VIEWPORT ADJUSTMENT
    # -------------------------------------------------------------------------
    def _calc_bird_x(self):
        return clamp(self.world_w * 0.27, 86.0, 260.0)

    def _update_viewport(self, win_w, win_h):
        if win_w <= 0 or win_h <= 0:
            return
        self.win_w = win_w
        self.win_h = win_h
        aspect = win_w / float(win_h)
        target_w = int(round(WORLD_H * aspect))

        if target_w >= MIN_WORLD_W:
            # Fill 100% of window with exact aspect ratio (no stretching, no black bars)
            self.world_w = target_w
            self.view_rect = pygame.Rect(0, 0, win_w, win_h)
        else:
            # Ultra-narrow strip fallback: keep playable minimum width centered
            self.world_w = MIN_WORLD_W
            scale = win_w / float(MIN_WORLD_W)
            vh = int(round(WORLD_H * scale))
            vy = (win_h - vh) // 2
            self.view_rect = pygame.Rect(0, vy, win_w, vh)

        self.world_surf = pygame.Surface((self.world_w, WORLD_H)).convert()
        self.scale_x = self.view_rect.width / float(self.world_w)
        self.scale_y = self.view_rect.height / float(WORLD_H)
        self.sky_cache = None
        if hasattr(self, "bird_x"):
            self.bird_x = self._calc_bird_x()

    def window_to_world(self, pos):
        wx = (pos[0] - self.view_rect.x) / max(1e-6, self.scale_x)
        wy = (pos[1] - self.view_rect.y) / max(1e-6, self.scale_y)
        return (wx, wy)

    # -------------------------------------------------------------------------
    # FILE UPLOAD (DIALOG OR DRAG-AND-DROP)
    # -------------------------------------------------------------------------
    def open_image_picker(self):
        if not HAS_TK:
            self.char_renderer.status_msg = "Drag & drop an image file directly onto the window!"
            return
        try:
            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            file_path = filedialog.askopenfilename(
                title="Select Custom Character Image",
                filetypes=[
                    ("All Image Files", "*.png *.jpg *.jpeg *.webp *.gif *.bmp *.ico *.tif *.tiff *.avif"),
                    ("All Files", "*.*"),
                ],
            )
            root.destroy()
            if file_path:
                self.apply_custom_image(file_path)
        except Exception:
            self.char_renderer.status_msg = "Drop an image file directly onto the game window."

    def apply_custom_image(self, file_path):
        if self.char_renderer.load_custom_image(file_path):
            self.settings["custom_image_path"] = file_path
            self.settings["use_custom_image"] = True
            self._write_save()
            self.audio.play("score")

    # -------------------------------------------------------------------------
    # GAMEPLAY LOGIC
    # -------------------------------------------------------------------------
    def reset_run(self, to_state="READY"):
        self.state = to_state
        self.bird_x = self._calc_bird_x()
        self.bird_y = PLAY_H * 0.44
        self.bird_vy = 0.0
        self.bird_angle = 0.0
        self.score = 0
        self.new_best_this_run = False
        self.pipes.clear()
        self.particles.clear()
        self.rainbow_trail.clear()
        self.popups.clear()
        self.shake_timer = 0.0
        self.flash_alpha = 0.0

    def trigger_flap(self):
        if self.studio_open:
            return
        if self.state == "MENU":
            self.reset_run("PLAYING")
        elif self.state == "READY":
            self.state = "PLAYING"
        elif self.state == "GAME_OVER":
            self.reset_run("READY")
            return
        elif self.state == "PAUSED":
            self.state = "PLAYING"
            return

        if self.state == "PLAYING":
            self.bird_vy = self.settings["flap"]
            self.wing_phase = 1.2
            self.audio.play("flap")
            self._spawn_flap_particles()

    def _spawn_flap_particles(self):
        trail = self.settings["trail"]
        bx, by = self.bird_x - 10, self.bird_y + 4
        if trail == "feathers":
            cols = [(255, 240, 175), (255, 206, 86), (255, 255, 255)]
            for _ in range(4):
                self.particles.append(Particle(
                    bx, by,
                    random.uniform(-110, -40), random.uniform(-40, 65),
                    random.uniform(0.45, 0.8), random.uniform(5, 8),
                    random.choice(cols), kind="feather", gravity=110.0,
                ))
        elif trail == "sparkles":
            cols = [(255, 245, 130), (140, 245, 255), (255, 160, 240)]
            for _ in range(6):
                self.particles.append(Particle(
                    bx, by,
                    random.uniform(-120, -25), random.uniform(-70, 70),
                    random.uniform(0.35, 0.65), random.uniform(5, 9),
                    random.choice(cols), kind="sparkle", gravity=40.0,
                ))
        elif trail == "rings":
            self.particles.append(Particle(
                bx, by + 4, -75, 12, 0.42, 16, (120, 248, 255), kind="ring", gravity=0.0
            ))
        elif trail == "smoke":
            for _ in range(4):
                self.particles.append(Particle(
                    bx, by,
                    random.uniform(-90, -30), random.uniform(-25, 35),
                    random.uniform(0.4, 0.7), random.uniform(7, 13),
                    (240, 246, 255), kind="smoke", gravity=-30.0,
                ))

    def _spawn_crash_particles(self):
        cols = [(255, 224, 96), (255, 120, 76), (255, 255, 255)]
        for _ in range(22):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(70, 260)
            self.particles.append(Particle(
                self.bird_x, self.bird_y,
                math.cos(ang) * spd, math.sin(ang) * spd - 60,
                random.uniform(0.45, 0.9), random.uniform(4, 9),
                random.choice(cols), kind="dot", gravity=420.0,
            ))

    def _spawn_score_particles(self):
        for _ in range(10):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(40, 140)
            self.particles.append(Particle(
                self.bird_x + 12, self.bird_y - 10,
                math.cos(ang) * spd, math.sin(ang) * spd - 40,
                random.uniform(0.35, 0.6), random.uniform(5, 8),
                (255, 232, 92), kind="sparkle", gravity=80.0,
            ))

    def _spawn_pipe_if_needed(self):
        speed = self.settings["speed"]
        spacing = clamp(speed * 1.18, 215.0, 320.0)
        spawn_x = self.world_w + 56
        if not self.pipes or (spawn_x - self.pipes[-1].x) >= spacing:
            gap = self.settings["gap"]
            margin = 74.0 + gap * 0.5
            gap_y = random.uniform(margin, PLAY_H - margin)
            moving = self.settings["moving_pipes"]
            self.pipes.append(PipePair(spawn_x, gap_y, gap, width=68, moving=moving, score_level=self.score))

    def _trigger_game_over(self):
        if self.state == "GAME_OVER":
            return
        self.state = "GAME_OVER"
        self.audio.play("hit")
        self._spawn_crash_particles()
        if self.settings["screen_shake"]:
            self.shake_timer = 0.28
        self.flash_alpha = 180.0
        if self.score > self.settings["best_score"]:
            self.settings["best_score"] = self.score
            self.new_best_this_run = True
            self._write_save()
            self.audio.play("best")

    def update(self, dt):
        self.elapsed += dt
        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
        if self.flash_alpha > 0:
            self.flash_alpha = max(0.0, self.flash_alpha - 540.0 * dt)

        # Gentle animation in Menu / Ready / Studio
        if self.state in ("MENU", "READY"):
            self.scroll_x = (self.scroll_x + self.settings["speed"] * 0.55 * dt) % 48.0
            self.wing_phase += dt * 9.5
            self.bird_y = PLAY_H * 0.44 + math.sin(self.elapsed * 3.8) * 11.0
            self.bird_angle = math.sin(self.elapsed * 3.8) * 5.0
            return

        if self.state == "PAUSED" or self.studio_open:
            self.wing_phase += dt * 6.0
            return

        # Update particles & popups in PLAYING and GAME_OVER
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]

        for pop in self.popups:
            pop[1] -= 42.0 * dt
            pop[3] -= dt
        self.popups = [pop for pop in self.popups if pop[3] > 0]

        if self.state == "PLAYING":
            speed = self.settings["speed"]
            self.scroll_x = (self.scroll_x + speed * dt) % 48.0
            self.wing_phase += dt * (16.0 if self.bird_vy < 0 else 8.0)

            # Bird physics
            self.bird_vy += self.settings["gravity"] * dt
            self.bird_vy = min(self.bird_vy, 680.0)
            self.bird_y += self.bird_vy * dt

            target_angle = clamp(self.bird_vy * 0.14, -28.0, 82.0)
            self.bird_angle = lerp(self.bird_angle, target_angle, clamp(dt * 11.0, 0.0, 1.0))

            # Rainbow trail history
            if self.settings["trail"] == "rainbow":
                self.rainbow_trail.append([self.bird_x - 8, self.bird_y])
                for pt in self.rainbow_trail:
                    pt[0] -= speed * dt
                if len(self.rainbow_trail) > 26:
                    self.rainbow_trail.pop(0)
            else:
                self.rainbow_trail.clear()

            # Continuous ambient sparkles/smoke when flying
            if self.settings["trail"] in ("sparkles", "smoke"):
                self.trail_accum += dt
                if self.trail_accum >= 0.055:
                    self.trail_accum = 0.0
                    kind = "sparkle" if self.settings["trail"] == "sparkles" else "smoke"
                    col = (255, 245, 160) if kind == "sparkle" else (242, 248, 255)
                    self.particles.append(Particle(
                        self.bird_x - 12, self.bird_y + random.uniform(-6, 6),
                        -speed * 0.35, random.uniform(-18, 18),
                        0.38, 6 if kind == "sparkle" else 9, col, kind=kind, gravity=0.0,
                    ))

            # Ceiling clamp
            radius = self.settings["char_size"] * 0.38  # Forgiving hitbox
            if self.bird_y < radius:
                self.bird_y = radius
                if self.bird_vy < 0:
                    self.bird_vy = 0.0

            # Pipes
            self._spawn_pipe_if_needed()
            for pipe in self.pipes:
                pipe.update(dt, speed, self.elapsed)
                if not pipe.passed and pipe.x + pipe.width * 0.5 < self.bird_x:
                    pipe.passed = True
                    self.score += 1
                    self.audio.play("score")
                    self._spawn_score_particles()
                    self.popups.append([self.bird_x + 8, self.bird_y - 28, "+1", 0.75])
                if pipe.collides_circle(self.bird_x, self.bird_y, radius):
                    self._trigger_game_over()

            self.pipes = [p for p in self.pipes if p.x + p.width > -40]

            # Ground collision
            if self.bird_y + radius >= PLAY_H:
                self.bird_y = PLAY_H - radius
                self._trigger_game_over()

        elif self.state == "GAME_OVER":
            radius = self.settings["char_size"] * 0.42
            if self.bird_y + radius < PLAY_H:
                self.bird_vy += self.settings["gravity"] * dt
                self.bird_y = min(PLAY_H - radius, self.bird_y + self.bird_vy * dt)
                self.bird_angle = min(88.0, self.bird_angle + 280.0 * dt)

    # -------------------------------------------------------------------------
    # RENDERING — BACKGROUND, PIPES, WORLD
    # -------------------------------------------------------------------------
    def _get_sky_surface(self, theme):
        key = (self.world_w, theme["sky_top"], theme["sky_bot"])
        if self.sky_cache is not None and self.sky_cache_key == key:
            return self.sky_cache
        surf = pygame.Surface((self.world_w, PLAY_H)).convert()
        top, bot = theme["sky_top"], theme["sky_bot"]
        for y in range(PLAY_H):
            t = y / float(PLAY_H - 1)
            col = lerp_color(top, bot, t)
            pygame.draw.line(surf, col, (0, y), (self.world_w, y))
        self.sky_cache = surf
        self.sky_cache_key = key
        return surf

    def _draw_background(self, surf, theme):
        surf.blit(self._get_sky_surface(theme), (0, 0))

        # Stars (night / sunset / auto dusk)
        if theme["stars"] > 0.02:
            for sx, sy, sr, ph in self.stars:
                tw = 0.55 + 0.45 * math.sin(self.elapsed * 2.5 + ph)
                a = int(255 * theme["stars"] * tw)
                x, y = int(sx * self.world_w), int(sy * PLAY_H)
                star_s = pygame.Surface((6, 6), pygame.SRCALPHA)
                pygame.draw.circle(star_s, (255, 255, 240, a), (3, 3), max(1, int(sr)))
                surf.blit(star_s, (x - 3, y - 3))

        # Sun / Moon disc with soft halo
        sun_x = int(self.world_w * 0.78)
        sun_y = 112
        halo = pygame.Surface((150, 150), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*theme["sun"][:3], 42), (75, 75), 70)
        pygame.draw.circle(halo, (*theme["sun"][:3], 95), (75, 75), 48)
        pygame.draw.circle(halo, (*theme["sun"][:3], 245), (75, 75), 32)
        surf.blit(halo, (sun_x - 75, sun_y - 75))

        # Clouds (parallax)
        cloud_col = theme["cloud"]
        for cx_f, cy, sc, spd in self.clouds:
            span = self.world_w + 180
            cx = int(((cx_f * span - self.elapsed * spd) % span) - 90)
            cw = int(84 * sc)
            ch = int(32 * sc)
            cs = pygame.Surface((cw + 20, ch + 20), pygame.SRCALPHA)
            pygame.draw.ellipse(cs, cloud_col, (10, ch // 2, cw, ch // 2 + 6))
            pygame.draw.circle(cs, cloud_col, (int(cw * 0.35), int(ch * 0.55)), int(ch * 0.45))
            pygame.draw.circle(cs, cloud_col, (int(cw * 0.62), int(ch * 0.46)), int(ch * 0.52))
            surf.blit(cs, (cx, int(cy)))

        # Distant skyline / silhouettes (slow parallax)
        city_off = (self.elapsed * 18.0) % 160.0
        for bx in range(-160, self.world_w + 160, 40):
            idx = (bx // 40)
            bh = 44 + ((idx * 37) % 68)
            rx = int(bx - city_off)
            pygame.draw.rect(surf, theme["city"], (rx, PLAY_H - bh - 26, 32, bh + 26))

        # Rolling hills (2 parallax layers)
        for layer, (col, speed_mul, base_y, amp, freq) in enumerate((
            (theme["hill_far"], 32.0, PLAY_H - 42, 22, 0.011),
            (theme["hill_near"], 58.0, PLAY_H - 18, 16, 0.017),
        )):
            pts = [(0, PLAY_H)]
            shift = self.elapsed * speed_mul
            for x in range(0, self.world_w + 24, 24):
                y = base_y + math.sin((x + shift) * freq + layer * 1.9) * amp
                pts.append((x, int(y)))
            pts.append((self.world_w, PLAY_H))
            pygame.draw.polygon(surf, col, pts)

    def _draw_ground(self, surf, theme):
        pygame.draw.rect(surf, theme["ground_dirt"], (0, PLAY_H, self.world_w, GROUND_H))
        pygame.draw.rect(surf, theme["ground_top"], (0, PLAY_H, self.world_w, 20))
        # Scrolling diagonal chevron stripes
        step = 24
        off = int(self.scroll_x) % step
        for x in range(-step, self.world_w + step, step):
            sx = x - off
            pts = [(sx, PLAY_H + 2), (sx + 12, PLAY_H + 2), (sx + 4, PLAY_H + 18), (sx - 8, PLAY_H + 18)]
            pygame.draw.polygon(surf, theme["ground_stripe"], pts)
        pygame.draw.line(surf, (42, 48, 56), (0, PLAY_H), (self.world_w, PLAY_H), 3)
        pygame.draw.line(surf, (0, 0, 0, 50), (0, PLAY_H + 20), (self.world_w, PLAY_H + 20), 2)

    def _draw_rainbow_trail(self, surf):
        if len(self.rainbow_trail) < 2:
            return
        palette = [(255, 72, 92), (255, 176, 56), (255, 238, 72), (76, 224, 128), (64, 196, 255), (178, 110, 255)]
        n = len(self.rainbow_trail)
        for i in range(1, n):
            p0 = self.rainbow_trail[i - 1]
            p1 = self.rainbow_trail[i]
            t = i / float(n)
            col = palette[int(t * len(palette)) % len(palette)]
            pygame.draw.line(surf, col, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), max(2, int(10 * t)))

    # -------------------------------------------------------------------------
    # RENDERING — HUD, OVERLAYS, & CUSTOMIZATION STUDIO
    # -------------------------------------------------------------------------
    def _draw_text_shadow(self, surf, font, text, color, center=None, topleft=None, topright=None, shadow=(18, 22, 34)):
        sh = font.render(text, True, shadow)
        fg = font.render(text, True, color)
        if center is not None:
            r = fg.get_rect(center=center)
        elif topright is not None:
            r = fg.get_rect(topright=topright)
        else:
            r = fg.get_rect(topleft=topleft or (0, 0))
        surf.blit(sh, (r.x + 2, r.y + 2))
        surf.blit(fg, r)
        return r

    def _draw_pill_button(self, surf, key, rect, label, bg=(30, 38, 58), hover_bg=(48, 60, 90),
                          fg=(255, 255, 255), active=False, active_bg=(46, 172, 245), font=None, radius=10):
        self.ui_buttons[key] = rect
        hovered = rect.collidepoint(self.mouse_world)
        col = active_bg if active else (hover_bg if hovered else bg)
        pygame.draw.rect(surf, col, rect, border_radius=radius)
        border_col = (255, 255, 255) if (active or hovered) else (92, 108, 138)
        pygame.draw.rect(surf, border_col, rect, 2 if active else 1, border_radius=radius)
        f = font or self.font_sm
        txt = f.render(label, True, fg)
        surf.blit(txt, txt.get_rect(center=rect.center))

    def _draw_slider(self, surf, key, rect, label, value, lo, hi, fmt="{:.0f}"):
        self.ui_sliders[key] = (rect, lo, hi)
        lbl = self.font_xs.render(label, True, (206, 218, 238))
        val_txt = self.font_xs.render(fmt.format(value), True, (118, 224, 255))
        surf.blit(lbl, (rect.x, rect.y - 18))
        surf.blit(val_txt, (rect.right - val_txt.get_width(), rect.y - 18))

        track_y = rect.centery
        pygame.draw.rect(surf, (46, 56, 78), (rect.x, track_y - 4, rect.w, 8), border_radius=4)
        frac = clamp((value - lo) / max(1e-6, hi - lo), 0.0, 1.0)
        fill_w = int(rect.w * frac)
        if fill_w > 0:
            pygame.draw.rect(surf, (56, 188, 255), (rect.x, track_y - 4, fill_w, 8), border_radius=4)
        knob_x = rect.x + fill_w
        pygame.draw.circle(surf, (255, 255, 255), (knob_x, track_y), 9)
        pygame.draw.circle(surf, (38, 146, 224), (knob_x, track_y), 9, 2)

    def _draw_hud(self, surf, theme):
        # Top-right compact toolbar
        btn_y = 14
        bw = 36
        gap = 8
        rx = self.world_w - 14

        mute_rect = pygame.Rect(rx - bw, btn_y, bw, 34)
        self._draw_pill_button(
            surf, "btn_mute", mute_rect, "X" if self.settings["muted"] else "S",
            bg=(24, 30, 48), active=self.settings["muted"], active_bg=(214, 68, 78), radius=9,
        )
        rx -= (bw + gap)

        if self.state in ("PLAYING", "PAUSED"):
            pause_rect = pygame.Rect(rx - bw, btn_y, bw, 34)
            self._draw_pill_button(
                surf, "btn_pause", pause_rect, ">" if self.state == "PAUSED" else "||",
                bg=(24, 30, 48), active=(self.state == "PAUSED"), active_bg=(238, 168, 42), radius=9,
            )
            rx -= (bw + gap)

        cust_w = 96 if self.world_w >= 420 else 76
        cust_rect = pygame.Rect(rx - cust_w, btn_y, cust_w, 34)
        self._draw_pill_button(
            surf, "btn_studio", cust_rect, "Studio" if cust_w < 90 else "Customize",
            bg=(36, 44, 72), hover_bg=(56, 70, 110), active=self.studio_open, active_bg=(56, 176, 252), radius=9,
        )

        # Best score pill (top-left)
        best_txt = f"BEST {self.settings['best_score']}"
        best_w = max(84, self.font_sm.size(best_txt)[0] + 22)
        badge = pygame.Surface((best_w, 32), pygame.SRCALPHA)
        pygame.draw.rect(badge, (18, 24, 42, 165), badge.get_rect(), border_radius=9)
        pygame.draw.rect(badge, (255, 255, 255, 65), badge.get_rect(), 1, border_radius=9)
        surf.blit(badge, (14, 14))
        self._draw_text_shadow(surf, self.font_sm, best_txt, (255, 224, 108), center=(14 + best_w // 2, 30))

        # Live Score (center-top)
        if self.state in ("PLAYING", "PAUSED", "READY"):
            self._draw_text_shadow(surf, self.font_xl, str(self.score), theme["hud_text"], center=(self.world_w // 2, 62))

    def _draw_menu_overlay(self, surf):
        cx = self.world_w // 2
        self._draw_text_shadow(surf, self.font_xl, "FLAPCRAFT", (255, 246, 182), center=(cx, 146))
        self._draw_text_shadow(surf, self.font_sm, "Responsive Arcade & Character Studio", (236, 246, 255), center=(cx, 186))

        bw = min(210, self.world_w - 60)
        play_rect = pygame.Rect(cx - bw // 2, 355, bw, 48)
        self._draw_pill_button(
            surf, "btn_play", play_rect, "PLAY NOW",
            bg=(48, 196, 108), hover_bg=(66, 218, 128), font=self.font_md, radius=14,
        )
        stud_rect = pygame.Rect(cx - bw // 2, 415, bw, 42)
        self._draw_pill_button(
            surf, "btn_studio_main", stud_rect, "CUSTOMIZE CHARACTER",
            bg=(40, 52, 86), hover_bg=(60, 76, 120), font=self.font_sm, radius=12,
        )
        hint = "Space / Click to Flap  |  Drop any image to fly as it"
        if self.world_w < 430:
            hint = "Tap / Space to Flap | C: Studio"
        self._draw_text_shadow(surf, self.font_xs, hint, (238, 244, 255), center=(cx, PLAY_H - 24))

    def _draw_ready_overlay(self, surf):
        cx = self.world_w // 2
        bob = math.sin(self.elapsed * 5.0) * 4.0
        self._draw_text_shadow(surf, self.font_lg, "GET READY!", (255, 244, 152), center=(cx, int(190 + bob)))
        self._draw_text_shadow(surf, self.font_sm, "Press SPACE or Click to Flap", (255, 255, 255), center=(cx, 232))

    def _draw_paused_overlay(self, surf):
        dim = pygame.Surface((self.world_w, WORLD_H), pygame.SRCALPHA)
        dim.fill((10, 14, 28, 145))
        surf.blit(dim, (0, 0))
        cx = self.world_w // 2
        self._draw_text_shadow(surf, self.font_lg, "PAUSED", (255, 255, 255), center=(cx, 240))
        res_rect = pygame.Rect(cx - 95, 285, 190, 44)
        self._draw_pill_button(surf, "btn_resume", res_rect, "RESUME (P)", bg=(48, 196, 108), hover_bg=(68, 218, 128), font=self.font_md, radius=12)
        rst_rect = pygame.Rect(cx - 95, 342, 190, 40)
        self._draw_pill_button(surf, "btn_restart", rst_rect, "RESTART (R)", bg=(52, 64, 96), hover_bg=(74, 90, 132), radius=12)

    def _draw_medal(self, surf, cx, cy, score):
        if score >= 50:
            name, main_c, hi_c, rim_c = "PLATINUM", (214, 236, 255), (255, 255, 255), (120, 168, 212)
        elif score >= 35:
            name, main_c, hi_c, rim_c = "GOLD", (248, 202, 54), (255, 244, 164), (176, 124, 18)
        elif score >= 20:
            name, main_c, hi_c, rim_c = "SILVER", (196, 206, 222), (242, 248, 255), (112, 124, 142)
        elif score >= 10:
            name, main_c, hi_c, rim_c = "BRONZE", (206, 130, 74), (244, 186, 138), (128, 72, 34)
        else:
            pygame.draw.circle(surf, (44, 52, 74), (cx, cy), 30)
            pygame.draw.circle(surf, (76, 88, 118), (cx, cy), 30, 2)
            t = self.font_xs.render("10+ Medal", True, (148, 162, 192))
            surf.blit(t, t.get_rect(center=(cx, cy)))
            return

        # Ribbon
        pygame.draw.polygon(surf, (214, 56, 78), [(cx - 12, cy - 22), (cx - 20, cy - 42), (cx - 4, cy - 36)])
        pygame.draw.polygon(surf, (214, 56, 78), [(cx + 12, cy - 22), (cx + 20, cy - 42), (cx + 4, cy - 36)])
        # Metallic coin
        pygame.draw.circle(surf, main_c, (cx, cy), 30)
        pygame.draw.circle(surf, hi_c, (cx - 8, cy - 8), 11)
        pygame.draw.circle(surf, rim_c, (cx, cy), 30, 3)
        pygame.draw.circle(surf, rim_c, (cx, cy), 22, 1)
        # Animated sparkle glint
        glint = (math.sin(self.elapsed * 4.5) + 1.0) * 0.5
        if glint > 0.55:
            gx, gy = cx + 14, cy - 14
            pygame.draw.line(surf, (255, 255, 255), (gx - 6, gy), (gx + 6, gy), 2)
            pygame.draw.line(surf, (255, 255, 255), (gx, gy - 6), (gx, gy + 6), 2)

        lbl = self.font_xs.render(name, True, hi_c)
        surf.blit(lbl, lbl.get_rect(center=(cx, cy + 44)))

    def _draw_game_over_overlay(self, surf):
        dim = pygame.Surface((self.world_w, WORLD_H), pygame.SRCALPHA)
        dim.fill((8, 12, 24, 125))
        surf.blit(dim, (0, 0))

        cx = self.world_w // 2
        card_w = min(330, self.world_w - 28)
        card_h = 260
        card = pygame.Rect(cx - card_w // 2, 162, card_w, card_h)

        self._draw_text_shadow(surf, self.font_lg, "GAME OVER", (255, 114, 96), center=(cx, 124))

        pygame.draw.rect(surf, (24, 30, 48), card, border_radius=18)
        pygame.draw.rect(surf, (92, 112, 152), card, 2, border_radius=18)

        # Left side: Medal
        self._draw_medal(surf, card.x + int(card_w * 0.28), card.y + 84, self.score)

        # Right side: Score & Best
        rx = card.x + int(card_w * 0.72)
        self._draw_text_shadow(surf, self.font_xs, "SCORE", (166, 184, 214), center=(rx, card.y + 42))
        self._draw_text_shadow(surf, self.font_lg, str(self.score), (255, 255, 255), center=(rx, card.y + 72))
        self._draw_text_shadow(surf, self.font_xs, "BEST", (166, 184, 214), center=(rx, card.y + 114))
        self._draw_text_shadow(surf, self.font_lg, str(self.settings["best_score"]), (255, 224, 108), center=(rx, card.y + 144))

        if self.new_best_this_run:
            badge = pygame.Rect(rx - 44, card.y + 166, 88, 20)
            pygame.draw.rect(surf, (238, 72, 92), badge, border_radius=6)
            t = self.font_xs.render("NEW BEST!", True, (255, 255, 255))
            surf.blit(t, t.get_rect(center=badge.center))

        # Action buttons
        btn_w = (card_w - 36) // 2
        again_rect = pygame.Rect(card.x + 14, card.bottom - 54, btn_w, 40)
        cust_rect = pygame.Rect(card.right - 14 - btn_w, card.bottom - 54, btn_w, 40)
        self._draw_pill_button(surf, "btn_retry", again_rect, "PLAY AGAIN", bg=(48, 196, 108), hover_bg=(68, 218, 128), radius=11)
        self._draw_pill_button(surf, "btn_studio_over", cust_rect, "CUSTOMIZE", bg=(48, 62, 102), hover_bg=(68, 86, 138), radius=11)

    def _draw_studio_overlay(self, surf):
        dim = pygame.Surface((self.world_w, WORLD_H), pygame.SRCALPHA)
        dim.fill((6, 10, 22, 175))
        surf.blit(dim, (0, 0))

        mw = min(520, self.world_w - 20)
        mh = 556
        mx = (self.world_w - mw) // 2
        my = (WORLD_H - mh) // 2
        modal = pygame.Rect(mx, my, mw, mh)

        pygame.draw.rect(surf, (20, 26, 42), modal, border_radius=16)
        pygame.draw.rect(surf, (82, 102, 146), modal, 2, border_radius=16)

        # Header
        self._draw_text_shadow(surf, self.font_md, "CUSTOMIZATION STUDIO", (255, 255, 255), topleft=(mx + 18, my + 14))
        close_rect = pygame.Rect(modal.right - 44, my + 11, 32, 30)
        self._draw_pill_button(surf, "studio_close", close_rect, "X", bg=(190, 56, 72), hover_bg=(224, 72, 90), radius=8)

        # Tab bar
        tabs = [("character", "Character"), ("visuals", "Visuals"), ("physics", "Physics")]
        pad = 16
        tw = (mw - pad * 2 - 12) // 3
        ty = my + 52
        for i, (tk_key, tk_lbl) in enumerate(tabs):
            tr = pygame.Rect(mx + pad + i * (tw + 6), ty, tw, 34)
            self._draw_pill_button(
                surf, f"tab_{tk_key}", tr, tk_lbl,
                bg=(30, 38, 60), active=(self.studio_tab == tk_key), active_bg=(46, 168, 245), radius=9,
            )

        body_x = mx + pad
        body_w = mw - pad * 2
        y = ty + 48

        if self.studio_tab == "character":
            # Live Preview & Upload Row
            prev_box = pygame.Rect(body_x, y, 88, 88)
            pygame.draw.rect(surf, (32, 42, 68), prev_box, border_radius=12)
            pygame.draw.rect(surf, (88, 114, 164), prev_box, 1, border_radius=12)
            self.char_renderer.draw(surf, prev_box.centerx, prev_box.centery, 0.0, self.settings, self.wing_phase)

            ux = prev_box.right + 12
            uw = body_w - prev_box.w - 12
            up_rect = pygame.Rect(ux, y, uw, 38)
            self._draw_pill_button(
                surf, "char_upload", up_rect, "Upload Custom Image (or Drop File)",
                bg=(46, 168, 245), hover_bg=(74, 190, 255), radius=10,
            )

            half_w = (uw - 8) // 2
            use_lbl = "Using: Custom" if (self.settings["use_custom_image"] and self.char_renderer.has_custom()) else "Using: Preset"
            self._draw_pill_button(
                surf, "char_toggle_src", pygame.Rect(ux, y + 46, half_w, 34), use_lbl,
                bg=(34, 44, 68), active=(self.settings["use_custom_image"] and self.char_renderer.has_custom()),
                active_bg=(48, 184, 112), font=self.font_xs, radius=9,
            )
            self._draw_pill_button(
                surf, "char_clear", pygame.Rect(ux + half_w + 8, y + 46, half_w, 34), "Clear Image",
                bg=(64, 42, 56), hover_bg=(98, 52, 68), font=self.font_xs, radius=9,
            )
            y += 96
            if self.char_renderer.status_msg:
                st = self.font_xs.render(self.char_renderer.status_msg[:54], True, (148, 224, 182))
                surf.blit(st, (body_x, y - 4))
                y += 18

            # Built-in Presets
            surf.blit(self.font_xs.render("Built-In Character Presets", True, (192, 206, 232)), (body_x, y))
            y += 20
            pw = (body_w - 18) // 4
            for i, (pkey, plbl) in enumerate(CHAR_PRESETS):
                is_act = (not self.settings["use_custom_image"]) and (self.settings["preset_char"] == pkey)
                self._draw_pill_button(
                    surf, f"preset_{pkey}", pygame.Rect(body_x + i * (pw + 6), y, pw, 32), plbl,
                    active=is_act, font=self.font_xs, radius=8,
                )
            y += 44

            # Custom Image Frame Mask
            surf.blit(self.font_xs.render("Custom Image Frame Mask", True, (192, 206, 232)), (body_x, y))
            y += 20
            mw3 = (body_w - 12) // 3
            for i, (mkey, mlbl) in enumerate(MASK_MODES):
                self._draw_pill_button(
                    surf, f"mask_{mkey}", pygame.Rect(body_x + i * (mw3 + 6), y, mw3, 32), mlbl,
                    active=(self.settings["mask_mode"] == mkey), font=self.font_xs, radius=8,
                )
            y += 56

            # Sliders: Zoom & Size
            self._draw_slider(surf, "sl_zoom", pygame.Rect(body_x, y, body_w, 22), "Image Zoom / Crop", self.settings["char_zoom"], 0.8, 2.5, "{:.2f}x")
            y += 52
            self._draw_slider(surf, "sl_size", pygame.Rect(body_x, y, body_w, 22), "In-Game Character Size", self.settings["char_size"], 28, 64, "{:.0f} px")
            y += 42

            # Toggles: Pitch Tilt & Wings Overlay
            hw = (body_w - 10) // 2
            self._draw_pill_button(
                surf, "tog_tilt", pygame.Rect(body_x, y, hw, 34),
                f"Pitch Tilt: {'ON' if self.settings['pitch_tilt'] else 'OFF'}",
                active=self.settings["pitch_tilt"], active_bg=(48, 184, 112), font=self.font_xs, radius=9,
            )
            self._draw_pill_button(
                surf, "tog_wings", pygame.Rect(body_x + hw + 10, y, hw, 34),
                f"Wings Overlay: {'ON' if self.settings['wings_overlay'] else 'OFF'}",
                active=self.settings["wings_overlay"], active_bg=(48, 184, 112), font=self.font_xs, radius=9,
            )

        elif self.studio_tab == "visuals":
            # World Theme (2 rows of 3)
            surf.blit(self.font_xs.render("World Theme", True, (192, 206, 232)), (body_x, y))
            y += 20
            cw = (body_w - 12) // 3
            for i, tkey in enumerate(THEME_ORDER):
                lbl = "Auto Cycle" if tkey == "auto" else THEMES[tkey]["label"]
                r = pygame.Rect(body_x + (i % 3) * (cw + 6), y + (i // 3) * 38, cw, 32)
                self._draw_pill_button(surf, f"theme_{tkey}", r, lbl, active=(self.settings["theme"] == tkey), font=self.font_xs, radius=8)
            y += 92

            # Pipe Style (5 items across 2 rows)
            surf.blit(self.font_xs.render("Pipe Style", True, (192, 206, 232)), (body_x, y))
            y += 20
            for i, (pkey, plbl) in enumerate(PIPE_STYLES):
                r = pygame.Rect(body_x + (i % 3) * (cw + 6), y + (i // 3) * 38, cw, 32)
                self._draw_pill_button(surf, f"pipe_{pkey}", r, plbl, active=(self.settings["pipe_style"] == pkey), font=self.font_xs, radius=8)
            y += 92

            # Trail Effects (6 items across 2 rows)
            surf.blit(self.font_xs.render("Flap Trail Effect", True, (192, 206, 232)), (body_x, y))
            y += 20
            for i, (trkey, trlbl) in enumerate(TRAIL_STYLES):
                r = pygame.Rect(body_x + (i % 3) * (cw + 6), y + (i // 3) * 38, cw, 32)
                self._draw_pill_button(surf, f"trail_{trkey}", r, trlbl, active=(self.settings["trail"] == trkey), font=self.font_xs, radius=8)
            y += 96

            # Audio & Screen Shake toggles
            hw = (body_w - 10) // 2
            self._draw_pill_button(
                surf, "tog_sound", pygame.Rect(body_x, y, hw, 36),
                f"Sound FX: {'OFF' if self.settings['muted'] else 'ON'}",
                active=(not self.settings["muted"]), active_bg=(48, 184, 112), font=self.font_xs, radius=9,
            )
            self._draw_pill_button(
                surf, "tog_shake", pygame.Rect(body_x + hw + 10, y, hw, 36),
                f"Screen Shake: {'ON' if self.settings['screen_shake'] else 'OFF'}",
                active=self.settings["screen_shake"], active_bg=(48, 184, 112), font=self.font_xs, radius=9,
            )

        elif self.studio_tab == "physics":
            # Difficulty Presets
            surf.blit(self.font_xs.render("Difficulty Preset", True, (192, 206, 232)), (body_x, y))
            y += 20
            dw = (body_w - 18) // 4
            for i, dkey in enumerate(("chill", "classic", "turbo", "nightmare")):
                r = pygame.Rect(body_x + i * (dw + 6), y, dw, 34)
                self._draw_pill_button(
                    surf, f"diff_{dkey}", r, DIFFICULTY_PRESETS[dkey]["label"],
                    active=(self.settings["difficulty"] == dkey), font=self.font_xs, radius=8,
                )
            y += 46

            # Moving Pipes Toggle
            self._draw_pill_button(
                surf, "tog_moving", pygame.Rect(body_x, y, body_w, 34),
                f"Moving Pipes: {'ON' if self.settings['moving_pipes'] else 'OFF'}",
                active=self.settings["moving_pipes"], active_bg=(238, 148, 42), font=self.font_sm, radius=9,
            )
            y += 60

            # Fine-Tuned Physics Sliders
            self._draw_slider(surf, "sl_grav", pygame.Rect(body_x, y, body_w, 22), "Gravity", self.settings["gravity"], 750.0, 2200.0, "{:.0f}")
            y += 52
            self._draw_slider(surf, "sl_flap", pygame.Rect(body_x, y, body_w, 22), "Flap Strength", -self.settings["flap"], 260.0, 560.0, "{:.0f}")
            y += 52
            self._draw_slider(surf, "sl_speed", pygame.Rect(body_x, y, body_w, 22), "Scroll Speed", self.settings["speed"], 130.0, 360.0, "{:.0f}")
            y += 52
            self._draw_slider(surf, "sl_gap", pygame.Rect(body_x, y, body_w, 22), "Pipe Gap", self.settings["gap"], 108.0, 220.0, "{:.0f} px")
            y += 42

            self._draw_pill_button(
                surf, "phys_reset", pygame.Rect(body_x, y, body_w, 34),
                "Reset Physics to Classic Defaults",
                bg=(52, 60, 84), hover_bg=(74, 86, 118), font=self.font_xs, radius=9,
            )

        # Footer Done Button
        done_rect = pygame.Rect(mx + pad, modal.bottom - 48, mw - pad * 2, 36)
        self._draw_pill_button(surf, "studio_done", done_rect, "DONE & SAVE", bg=(48, 196, 108), hover_bg=(68, 218, 128), radius=10)

    def render(self):
        self.ui_buttons.clear()
        self.ui_sliders.clear()

        theme = get_blended_theme(self.settings["theme"], self.elapsed)
        surf = self.world_surf

        self._draw_background(surf, theme)

        # Pipes
        p_style = self.settings["pipe_style"]
        for pipe in self.pipes:
            draw_pipe_segment(surf, pipe.top_rect(), True, p_style)
            draw_pipe_segment(surf, pipe.bot_rect(), False, p_style)

        # Rainbow ribbon & particles behind bird
        self._draw_rainbow_trail(surf)
        for p in self.particles:
            p.draw(surf)

        # Character
        self.char_renderer.draw(surf, self.bird_x, self.bird_y, self.bird_angle, self.settings, self.wing_phase)

        # Ground
        self._draw_ground(surf, theme)

        # Score popups
        for x, y, text, life in self.popups:
            self._draw_text_shadow(surf, self.font_md, text, (255, 242, 120), center=(int(x), int(y)))

        # Impact flash
        if self.flash_alpha > 1.0:
            fl = pygame.Surface((self.world_w, WORLD_H), pygame.SRCALPHA)
            fl.fill((255, 255, 255, int(self.flash_alpha)))
            surf.blit(fl, (0, 0))

        # HUD & Overlays
        self._draw_hud(surf, theme)

        if self.studio_open:
            self._draw_studio_overlay(surf)
        elif self.state == "MENU":
            self._draw_menu_overlay(surf)
        elif self.state == "READY":
            self._draw_ready_overlay(surf)
        elif self.state == "PAUSED":
            self._draw_paused_overlay(surf)
        elif self.state == "GAME_OVER":
            self._draw_game_over_overlay(surf)

        # Present onto actual resizable window with screen-shake offset
        self.window.fill((12, 16, 28))
        shake_x = shake_y = 0
        if self.shake_timer > 0:
            mag = int(10 * (self.shake_timer / 0.28))
            shake_x = random.randint(-mag, mag)
            shake_y = random.randint(-mag, mag)

        if self.view_rect.size == (self.world_w, WORLD_H):
            self.window.blit(surf, (self.view_rect.x + shake_x, self.view_rect.y + shake_y))
        else:
            scaled = pygame.transform.smoothscale(surf, self.view_rect.size)
            self.window.blit(scaled, (self.view_rect.x + shake_x, self.view_rect.y + shake_y))

        pygame.display.flip()

    # -------------------------------------------------------------------------
    # INPUT HANDLING
    # -------------------------------------------------------------------------
    def _apply_slider_value(self, key, wx):
        if key not in self.ui_sliders:
            return
        rect, lo, hi = self.ui_sliders[key]
        frac = clamp((wx - rect.x) / max(1.0, rect.w), 0.0, 1.0)
        val = lerp(lo, hi, frac)

        if key == "sl_zoom":
            self.settings["char_zoom"] = round(val, 2)
        elif key == "sl_size":
            self.settings["char_size"] = int(round(val))
        elif key == "sl_grav":
            self.settings["gravity"] = round(val, 0)
            self.settings["difficulty"] = "custom"
        elif key == "sl_flap":
            self.settings["flap"] = -round(val, 0)
            self.settings["difficulty"] = "custom"
        elif key == "sl_speed":
            self.settings["speed"] = round(val, 0)
            self.settings["difficulty"] = "custom"
        elif key == "sl_gap":
            self.settings["gap"] = round(val, 0)
            self.settings["difficulty"] = "custom"

    def _handle_button_click(self, key):
        self.audio.play("click")

        if key == "btn_mute" or key == "tog_sound":
            self.settings["muted"] = not self.settings["muted"]
            self.audio.muted = self.settings["muted"]
            self._write_save()
            return
        if key == "btn_pause":
            self.state = "PLAYING" if self.state == "PAUSED" else "PAUSED"
            return
        if key in ("btn_studio", "btn_studio_main", "btn_studio_over"):
            self.studio_open = not self.studio_open
            return
        if key in ("studio_close", "studio_done"):
            self.studio_open = False
            self._write_save()
            return
        if key == "btn_play":
            self.reset_run("READY")
            return
        if key == "btn_resume":
            self.state = "PLAYING"
            return
        if key in ("btn_restart", "btn_retry"):
            self.reset_run("READY")
            return

        # Studio tabs
        if key.startswith("tab_"):
            self.studio_tab = key[4:]
            return

        # Character controls
        if key == "char_upload":
            self.open_image_picker()
            return
        if key == "char_toggle_src":
            if self.char_renderer.has_custom():
                self.settings["use_custom_image"] = not self.settings["use_custom_image"]
                self._write_save()
            else:
                self.open_image_picker()
            return
        if key == "char_clear":
            self.char_renderer.clear_custom()
            self.settings["custom_image_path"] = ""
            self.settings["use_custom_image"] = False
            self._write_save()
            return
        if key.startswith("preset_"):
            self.settings["preset_char"] = key[7:]
            self.settings["use_custom_image"] = False
            self._write_save()
            return
        if key.startswith("mask_"):
            self.settings["mask_mode"] = key[5:]
            self._write_save()
            return
        if key == "tog_tilt":
            self.settings["pitch_tilt"] = not self.settings["pitch_tilt"]
            self._write_save()
            return
        if key == "tog_wings":
            self.settings["wings_overlay"] = not self.settings["wings_overlay"]
            self._write_save()
            return

        # Visual controls
        if key.startswith("theme_"):
            self.settings["theme"] = key[6:]
            self.sky_cache = None
            self._write_save()
            return
        if key.startswith("pipe_"):
            self.settings["pipe_style"] = key[5:]
            self._write_save()
            return
        if key.startswith("trail_"):
            self.settings["trail"] = key[6:]
            self.rainbow_trail.clear()
            self._write_save()
            return
        if key == "tog_shake":
            self.settings["screen_shake"] = not self.settings["screen_shake"]
            self._write_save()
            return

        # Physics controls
        if key.startswith("diff_"):
            dkey = key[5:]
            p = DIFFICULTY_PRESETS[dkey]
            self.settings["difficulty"] = dkey
            self.settings["gravity"] = p["gravity"]
            self.settings["flap"] = p["flap"]
            self.settings["speed"] = p["speed"]
            self.settings["gap"] = p["gap"]
            self.settings["moving_pipes"] = p["moving_pipes"]
            self._write_save()
            return
        if key == "tog_moving":
            self.settings["moving_pipes"] = not self.settings["moving_pipes"]
            self._write_save()
            return
        if key == "phys_reset":
            self._handle_button_click("diff_classic")
            return

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._write_save()
                return False

            elif event.type == pygame.VIDEORESIZE:
                self._update_viewport(event.w, event.h)

            elif event.type == pygame.DROPFILE:
                # Drag-and-drop any image directly onto the window
                self.apply_custom_image(event.file)

            elif event.type == pygame.MOUSEMOTION:
                self.mouse_world = self.window_to_world(event.pos)
                if self.active_slider is not None:
                    self._apply_slider_value(self.active_slider, self.mouse_world[0])

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and self.active_slider is not None:
                    self.active_slider = None
                    self._write_save()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.mouse_world = self.window_to_world(event.pos)

                # Check sliders first
                hit_slider = False
                for skey, (srect, _, _) in self.ui_sliders.items():
                    if srect.inflate(14, 14).collidepoint(self.mouse_world):
                        self.active_slider = skey
                        self._apply_slider_value(skey, self.mouse_world[0])
                        hit_slider = True
                        break
                if hit_slider:
                    continue

                # Check UI buttons (reverse order so top-most overlay buttons win)
                clicked_btn = None
                for bkey, brect in reversed(list(self.ui_buttons.items())):
                    if brect.collidepoint(self.mouse_world):
                        clicked_btn = bkey
                        break

                if clicked_btn:
                    self._handle_button_click(clicked_btn)
                elif not self.studio_open:
                    self.trigger_flap()

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    if not self.studio_open:
                        self.trigger_flap()
                elif event.key == pygame.K_c:
                    self.studio_open = not self.studio_open
                    if not self.studio_open:
                        self._write_save()
                elif event.key in (pygame.K_p, pygame.K_ESCAPE):
                    if self.studio_open:
                        self.studio_open = False
                        self._write_save()
                    elif self.state == "PLAYING":
                        self.state = "PAUSED"
                    elif self.state == "PAUSED":
                        self.state = "PLAYING"
                elif event.key == pygame.K_r and not self.studio_open:
                    self.reset_run("READY")
                elif event.key == pygame.K_m:
                    self.settings["muted"] = not self.settings["muted"]
                    self.audio.muted = self.settings["muted"]
                    self._write_save()
                elif event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()

        return True

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(120) / 1000.0
            dt = min(dt, 0.05)  # Clamp delta-time during window drags
            running = self.handle_events()
            self.update(dt)
            self.render()
        pygame.quit()
        sys.exit(0)


if __name__ == "__main__":
    FlapCraftGame().run()
