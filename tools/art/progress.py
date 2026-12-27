"""Writes how far a render has got to build/progress/<job>.json, for anything that wants to show it."""

import json
import os
import pathlib
import time

FOLDER = pathlib.Path(__file__).resolve().parents[2] / "build" / "progress"


class Progress:
    def __init__(self, job, total):
        self.path = FOLDER / (job + ".json")
        self.data = {"job": job, "done": 0, "total": total, "started": time.time()}
        FOLDER.mkdir(parents=True, exist_ok=True)
        self._write()

    def step(self):
        self.data["done"] += 1
        self._write()

    def _write(self):
        self.data["updated"] = time.time()
        # Swapped into place, so that a reader never sees half a file.
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.data))
        os.replace(temporary, self.path)
