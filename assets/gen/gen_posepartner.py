#!/usr/bin/env python3
"""Generates assets/28d_posepartner.json (the pose partner ABPs) and assets/55_posepartner_play.json (the manager's per-bone partner code:
columns, reference pose, writing the frames; after 50_manager_ui.json, which holds the signatures) - animated custom poses, stage 2;
posepartner.py. The bone lists and the reference pose are read from the player's own game install at build time, so neither file is
checked in (.gitignore)."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from bpdsl import write
import posepartner

if __name__ == "__main__":
    here = os.path.dirname(__file__)
    write(os.path.join(here, "..", posepartner.JSON_NAME), posepartner.assets())
    write(os.path.join(here, "..", posepartner.PLAY_JSON_NAME), posepartner.play_assets())
