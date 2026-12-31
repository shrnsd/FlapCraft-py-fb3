# FlapCraft

A single-file Flappy Bird game written in Python using Pygame.

It adjusts to whatever window size you drag it to without stretching the graphics, and lets you swap the bird for any image on your computer.

## Features
- Resizes cleanly to any window shape (widescreen, square, or tall)
- Upload or drag-and-drop any image as your character, with circle/rounded masks and zoom
- Built-in character presets, background themes, pipe styles, and flap trails
- Adjustable gravity, flap strength, speed, pipe gap, and moving pipes
- Built-in synthesized sound effects (no external audio files needed)
- Saves your high score and settings automatically to a local JSON file

## How to run
Requires Python 3.9 or newer.

```bash
pip install pygame pillow
python index.py
```

## Controls
- Space / Up / W / Left-click: Flap
- C: Open customize menu
- P or Esc: Pause
- R: Restart
- M: Mute / unmute
- F11: Fullscreen
