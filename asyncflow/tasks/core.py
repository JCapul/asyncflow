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
    def decorator(afunc):
        @functools.wraps(afunc)
        def wrapped(ctx, node, inputs):
            async def coroutine(ctx, node, inputs):
                logger.debug(f"{node} awaits inputs {list(inputs.keys())}")
                inputs = await gather(inputs)
                logger.debug(f"{node} received inputs {inputs}")

                result = restore_state(ctx, node, inputs)
                if result is not None:
                    logger.debug(f"{node} returning result from existing state (result: {result})")
                    return result
                try:
                    result = await afunc(ctx, node, inputs)
                except asyncio.CancelledError:
                    logger.warning(f"{node} cancelled")
                    raise
                except Exception as e:
                    logger.exception(f"{node} raised an exception", exc_info=e)
                    raise
                else:
                    logger.debug(f"{node} completed (result: {result})")
                    save_state(ctx, node, inputs, result)
                    return result

            task = asyncio.create_task(coroutine(ctx, node, inputs), name=node.name)
            task.add_done_callback(lambda _: logger.debug(f"{node} execution finished"))
            return task
        return wrapped
    return decorator


def restore_state(ctx, node, inputs):
    state = ctx.state.restore(node.name)
    if state is None:
        logger.debug(f"{node} has no pre-existing state")
        return
    else:
        state_inputs, result = state
        # TODO: add other state equality checks, e.g. props
        if state_inputs == inputs:
            logger.debug(f"{node} has valid pre-existing state")
            return result
        else:
            logger.debug(f"{node} pre-existing state is dirty")
            return

def save_state(ctx, node, inputs, results):
    # add a hash to check state equality in restore_state
    logger.debug(f"{node} saving state")
    ctx.state.save(node.name, (inputs, results))
