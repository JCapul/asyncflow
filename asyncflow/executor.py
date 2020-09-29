# -*- coding: utf-8 -*-

import asyncio
import signal
import logging
from concurrent.futures import ProcessPoolExecutor

from asyncflow.workflow import Workflow

logger = logging.getLogger(__name__)


def worker_init(debug):
    """
    ProcessPool workers initializing function
    """
    if debug:
        logging.basicConfig(level=logging.DEBUG)
    logger = logging.getLogger("worker")
    logger.debug("Initiatlizing worker")

    # hack to avoid tracebacks from ProcessPool internals in case of KeyboardInterrup
    # default SIGINT handler must be reset in worker function target otherwise Ctrl+C won't work
    signal.signal(signal.SIGINT, signal.SIG_IGN)


class patched:
    """
    Patch the function submitted to the worker pool to reset the SIGINT handler

    Usual python decorator (with functools.wraps) will not work this way due to pickling error
    in multiprocessing module unless the decorator is applied directly on the function definition,
    and for the moment we want to hide this hack away from the builtin task module.
    """
    def __init__(self, func):
        self.func = func

    def __call__(self, *args, **kwargs):
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        return self.func(*args, **kwargs)


class Executor(ProcessPoolExecutor):
    def __init__(self, max_workers=1, debug=False):
        super().__init__(max_workers, initializer=worker_init, initargs=(debug,))

    async def async_run(self, func, *args):
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(self, patched(func), *args)
        
