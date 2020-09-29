# -*- coding: utf-8 -*-

import asyncio
import functools
import logging


logger = logging.getLogger(__name__)


async def gather(inputs):
    """
    Await for all inputs in the form of a dict of tasks
    """
    return dict(zip(inputs.keys(), await asyncio.gather(*inputs.values())))


def task():
    """
    Decorate an asynchronous function with basic logging and make it returns a asyncio Task
    """

    def decorator(afunc):
        @functools.wraps(afunc)
        def wrapped(**kwargs):
            async def f():
                name = kwargs["name"]
                log_header = f"'{name}' ({afunc.__name__})"
                logger.debug(f"{log_header} scheduled")
                try:
                    ret = await afunc(**kwargs)
                except asyncio.CancelledError:
                    logger.warning(f"{log_header} cancelled")
                    raise
                except Exception as e:
                    logger.exception(f"{log_header} raised an exception", exc_info=e)
                    raise
                else:
                    logger.debug(f"{log_header} completed (results: {ret})")
                    return ret

            return asyncio.create_task(f())

        return wrapped

    return decorator
