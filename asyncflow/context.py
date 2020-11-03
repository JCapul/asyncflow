# -*- coding: utf-8 -*-

import logging

from asyncflow.executor import Executor
from asyncflow.state import StateManager

logger = logging.getLogger(__name__)


class ExecutionContext:
    def __init__(self, debug=False):
        logger.debug("new execution context created")
        self.debug = debug
        self.executor = Executor(max_workers=1, debug=debug)
        self.state = StateManager()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        logger.debug("closing execution context")
        self.executor.shutdown(wait=True)
