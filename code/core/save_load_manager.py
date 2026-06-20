"""Pickle-based level save/load.

Loading reads files bundled with the build (works on desktop and in the pygbag
browser virtual filesystem). Saving writes to disk on desktop; in the browser the
filesystem is typically read-only, so a failed write degrades gracefully to an
in-memory store for the current session instead of crashing the game.
"""

import os
import pickle


class SaveLoadSystem:
    # Session fallback store shared across instances, used when disk writes fail
    # (e.g. the pygbag/browser virtual filesystem is read-only).
    _memory_store = {}

    def __init__(self, file_extension, save_folder):
        self.file_extension = file_extension
        self.save_folder = save_folder

    def _path(self, name):
        return self.save_folder + "/" + name + self.file_extension

    def save_data(self, data, name):
        try:
            os.makedirs(self.save_folder, exist_ok=True)
            with open(self._path(name), "wb") as data_file:
                pickle.dump(data, data_file)
        except OSError:
            # Read-only filesystem (browser): keep it for this session only.
            SaveLoadSystem._memory_store[self._path(name)] = data

    def load_data(self, name):
        path = self._path(name)
        if path in SaveLoadSystem._memory_store:
            return SaveLoadSystem._memory_store[path]
        with open(path, "rb") as data_file:
            return pickle.load(data_file)
