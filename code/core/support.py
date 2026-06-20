#### IMPORTS
from functools import cache
from os import walk

from pygame.image import load as loadImage

from core.save_load_manager import SaveLoadSystem
from core.settings import *


# --- Asset cache (Flyweight) --------------------------------------------------
# Loading images is disk I/O + surface decode. Several sprites used to reload the
# same folder on every spawn (e.g. an explosion per enemy, the qubit-bullet sheet
# per bullet). These memoize by path so each folder is read once and the decoded
# surfaces are shared for the rest of the session. Callers must treat the returned
# surfaces as read-only (index/blit-from them, don't mutate in place); anything
# that needs to transform a frame (e.g. flip) already makes its own copy.
@cache
def load_images_cached(path):
    return import_images_from_folder(path)


@cache
def load_images_dict_cached(path):
    return import_images_from_folder_as_dict(path)


def import_images_from_folder(path):
    surface_list = []

    for _folder_name, _sub_folders, file_names in walk(path):
        for file_name in file_names:
            full_path = path + '/' + file_name
            image_surface = loadImage(full_path).convert_alpha()
            surface_list.append(image_surface)

    return surface_list


def import_images_from_folder_as_dict(path):
    surface_list = {}

    for _folder_name, _sub_folders, file_names in walk(path):
        for file_name in file_names:
            full_path = path + '/' + file_name
            image_surface = loadImage(full_path).convert_alpha()
            surface_list[file_name.split('.')[0]] = (
                image_surface  # Get only file name as dictionary key without the file extension
            )

    return surface_list


def _node_position(index):
    """Overworld node position. The first len(OVERWORLD_NODE_POSITIONS) levels use
    the ORIGINAL authored layout unchanged. Added levels EXTEND that same wave by
    repeating the authored step deltas (same gaps + slope angles) cyclically, so
    the wave continues seamlessly to the right with no overlap. The overworld
    scrolls to reach them."""
    positions = OVERWORLD_NODE_POSITIONS
    n = len(positions)
    if index < n:
        return positions[index]
    # step deltas between consecutive authored nodes define the wave's shape
    deltas = [(positions[i + 1][0] - positions[i][0], positions[i + 1][1] - positions[i][1]) for i in range(n - 1)]
    x, y = positions[-1]
    for k in range(index - (n - 1)):
        dx, dy = deltas[k % len(deltas)]
        x += dx
        y += dy
    return (x, y)


def _node_graphics(index):
    """Node animation folder for a level. Authored levels use their own art; every
    editor-added level reuses the generic 'LEVEL X' node art (graphics/overworld/5)
    rather than duplicating LEVEL 1/2/... labels."""
    import os

    path = f'graphics/overworld/{index}'
    if os.path.isdir(path):
        return path
    return 'graphics/overworld/5'


def import_levels(folder_name):
    import os
    import re

    saved_levels = {}

    # Gather level_<n>.qvania files and order them by their numeric index, so the
    # overworld node order matches the level numbers (and stays contiguous).
    levels = []
    if os.path.isdir(folder_name):
        for name in os.listdir(folder_name):
            m = re.fullmatch(r"level_(\d+)" + re.escape(SAVE_FILE_EXTENSION), name)
            if m:
                levels.append((int(m.group(1)), name))
    levels.sort()

    saveloadmanager = SaveLoadSystem(SAVE_FILE_EXTENSION, SAVE_FOLDER_NAME)
    for index, (_num, file_name) in enumerate(levels):
        key = file_name.split('.')[0]
        saved_levels[key] = {
            'data': saveloadmanager.load_data(key),
            'node_position': _node_position(index),
            'node_graphics': _node_graphics(index),
            'unlock': index + 1,
        }

    return saved_levels
