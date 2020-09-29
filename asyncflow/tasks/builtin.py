# -*- coding: utf-8 -*-

import os
import tempfile
import subprocess
import logging
from pathlib import Path

from asyncflow.tasks.core import task, gather

logger = logging.getLogger(__name__)


def _bash(name, script, inputs, outputs):
    """
    Runs a bash script setting inputs as bash variables and gathering outputs from bash variables
    """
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
async def bash(*, ctx, name, script, inputs=None, outputs=None):
    """
    Asynchronously execute a bash script in a worker process
    """
    logger.debug(f"'{name}' (bash) await inputs {list(inputs.keys())}")
    inputs = await gather(inputs)
    logger.debug(f"'{name}' (bash) received inputs {inputs}")

    logger.debug(f"'{name}' (bash) submits script to executor")
    return await ctx.executor.async_run(_bash, name, script, inputs, outputs)


@task()
async def parameter(*, ctx, name, value):
    """
    Asynchronous wrapper task around a parameter
    """
    return {"value": value}
