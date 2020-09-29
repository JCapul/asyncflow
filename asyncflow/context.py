# -*- coding: utf-8 -*-

import logging

from asyncflow.executor import Executor

logger = logging.getLogger(__name__)


class ExecutionContext:
    def __init__(self, executor=None, debug=False):
        logger.debug("new execution context created")
        self.executor = executor or Executor(max_workers=1, debug=debug)
        self.debug = debug

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        logger.debug("closing execution context")
        self.executor.shutdown(wait=True)
