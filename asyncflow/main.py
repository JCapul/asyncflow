# -*- coding: utf-8 -*-

import asyncio
import logging

from asyncflow.workflow import Workflow
from asyncflow.context import ExecutionContext

logger = logging.getLogger(__name__)


def run(wf_dict, debug=False):
    """
    Run the workflow through asyncio
    """
    wf = Workflow(wf_dict)

    with ExecutionContext(debug=debug) as ctx:
        try:
            asyncio.run(wf.run(ctx), debug=debug)
        except KeyboardInterrupt:
            logger.warning("workflow interrupted by Ctrl+C")
