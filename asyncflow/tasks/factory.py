# -*- coding: utf-8 -*-

import logging

from asyncflow.tasks.builtin import bash, parameter

logger = logging.getLogger(__name__)


class TaskError(Exception):
    pass


def task_factory(ctx, node, inputs):
    if node.type == "bash":
        if "script" not in node.properties:
            raise TaskError(f"bash node '{node.name}' has no 'script' attribute")
        return bash(
            ctx=ctx,
            name=node.name,
            script=node.properties["script"],
            inputs=inputs,
            outputs=node.outputs,
        )
    elif node.type == "parameter":
        if "default" not in node.properties:
            raise TaskError(f"parameter node '{node.name}' has no 'default' attribute")
        return parameter(ctx=ctx, name=node.name, value=node.properties["default"])
    else:
        raise Exception(f"Unknown node type: {node.type}")
