# -*- coding: utf-8 -*-

import os
import asyncio
import functools
import logging

logger = logging.getLogger(__name__)


async def gather(inputs):
    """
    Await for all inputs in the form of a dict of tasks
    """
    logger.debug(f"gather: await inputs {list(inputs.keys())}")
    ret = dict(zip(inputs.keys(), await asyncio.gather(*inputs.values())))
    logger.debug(f"gather: got inputs {ret}")
    return ret


def task():
    """
    Decorate an asynchronous function with basic logging and make it returns a asyncio Task
    """

    def decorator(afunc):
        @functools.wraps(afunc)
        def wrapped(**kwargs):
            async def f():
                name = kwargs["name"]
                log_header = f"task '{name}' ({afunc.__name__})"
                logger.debug(f"{log_header} scheduled")
                try:
                    ret = await afunc(**kwargs)
                except asyncio.CancelledError:
                    logger.warning(f"{log_header} cancelled")
                else:
                    logger.debug(f"{log_header} completed (results: {ret})")
                    return ret

            return asyncio.create_task(f())

        return wrapped

    return decorator
