# -*- coding: utf-8 -*-

import os
import asyncio
import tempfile
import subprocess
import signal
import logging
from pathlib import Path

from asyncflow.tasks.core import task, gather

logger = logging.getLogger(__name__)


def _bash(name, script, inputs, outputs):
    """
    Runs a bash script setting inputs as bash variables and gathering outputs from bash variables
    """
    # SIGINT handler was deactivated upon worker process initialization to avoid
    # tracebacks from ProcessPool internals in case of KeyboardInterrup
    signal.signal(signal.SIGINT, signal.SIG_DFL)

    logger = logging.getLogger("worker")

    # augment user bash script with commands to manage inputs and outputs
    lines = script.split("\n")
    l = ["#!/bin/bash\n"]
    if inputs:
        l += [f'{k}="{v}"' for k, v in inputs.items()]
    l += ["\n# START OF USER SCRIPT\n"]
    l += lines
    l += ["\n# END OF USER SCRIPT\n"]
    if outputs:
        l += [f'printf "${k}" > {k}' for k in outputs]
    script = "\n".join(l)
    logger.debug(f"Generated '{name}' script: \n{script}")

    with tempfile.TemporaryDirectory() as d:
        d = "/tmp"  # for debug
        filepath = Path(d) / f"{name}.sh"
        with open(filepath, "w") as f:
            f.write(script)
        os.chmod(filepath, 0o700)
        logger.debug(f"Running bash script: {filepath}")
        subprocess.run(filepath, cwd=d, check=True)
        ret = dict()
        for output in outputs:
            with open(Path(d) / output, "r") as f:
                ret[output] = "".join(f.readlines())
    return ret


@task()
async def bash(*, name, executor, script, inputs=None, outputs=None):
    """
    Asynchronously execute a bash script in a worker process
    """
    inputs = await gather(inputs)

    logger.debug(f"task '{name}' (bash) submits script to executor")
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(executor, _bash, name, script, inputs, outputs)


@task()
async def parameter(*, name, value):
    """
    Asynchronous wrapper task around a parameter
    """
    return {"value": value}
