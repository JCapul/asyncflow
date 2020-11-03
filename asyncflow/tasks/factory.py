# -*- coding: utf-8 -*-

import logging

from asyncflow.tasks.builtin import bash, parameter, result

logger = logging.getLogger(__name__)


class TaskError(Exception):
    pass


def task_factory(ctx, node, inputs):
    if node.type == "bash":
        if "script" not in node.properties:
            raise TaskError(f"bash node '{node.name}' has no 'script' attribute")
        return bash(ctx, node, inputs)
    elif node.type == "parameter":
        if "default" not in node.properties:
            raise TaskError(f"parameter node '{node.name}' has no 'default' attribute")
        return parameter(ctx, node, inputs)
    elif node.type == "result":
        return result(ctx, node, inputs)
    else:
        raise Exception(f"Unknown node type: {node.type}")
