# -*- coding: utf-8 -*-
import shelve
import logging

logger = logging.getLogger(__name__)


class StateManager:
    def __init__(self, name=None):
        self._filename = name or "workflow.shelve"

    def save(self, key, d):
        with shelve.open(self._filename) as db:
            db[key] = d

    def restore(self, key):
        with shelve.open(self._filename) as db:
            return db[key] if key in db else None