#!/usr/bin/env python
# -*- coding: utf-8 -*-

import asyncio
import signal
import logging
from concurrent.futures import ProcessPoolExecutor

from asyncflow.dag import Dag
from asyncflow.tasks.builtin import bash, parameter

logger = logging.getLogger(__name__)


async def fetch_from(task, output_name):
    """
    Await for 'task' and return the requested output
    """
    outputs = await task
    return outputs[output_name]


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


class Workflow:
    """
    Execute a DAG of tasks generated as dependent asyncio Tasks
    """

    def __init__(self, dag_dict):
        self._dag = Dag(dag_dict)

    def run_through(self, node, debug=False):
        node_list = self._dag.sorted_through(node)
        self.run(node_list, debug)

    def run_until(self, node, debug=False):
        node_list = self._dag.sorted_until(node)
        self.run(node_list, debug)

    def run(self, node_list=None, debug=False):
        """
        Run the workflow through asyncio
        """
        if not node_list:
            node_list = self._dag.sorted()

        with ProcessPoolExecutor(
            max_workers=1, initializer=worker_init, initargs=(debug,)
        ) as executor:
            try:
                asyncio.run(self._run(node_list, executor), debug=debug)
            except KeyboardInterrupt:
                logger.warning("workflow interrupted by Ctrl+C")

    async def _run(self, node_list, executor):
        """
        Spawn tasks and wait for their completion
        """
        logger.debug("workflow scheduled for execution")
        tasks = self._spawn_tasks(node_list, executor)
        done, pending = await asyncio.wait(tasks)
        assert not pending
        logger.debug(
            f"workflow has finished (tasks executed: {[t.get_name() for t in done]})"
        )

    def _spawn_tasks(self, node_list, executor):
        """
        Generate and schedule asyncio Tasks from all Dag tasks topologically sorted
        """
        tasks = dict()

        def _gen_input_fetchers(tasks, node_data):
            inputs = node_data.get("inputs", {})
            ret = {}
            for input_name, input_info in inputs.items():
                parent_task, parent_port = input_info.split(".")
                ret[input_name] = fetch_from(tasks[parent_task], parent_port)
            return ret

        for node_name in node_list:
            node_data = self._dag.get(node_name)
            node_type = node_data["type"]
            task = None
            if node_type == "bash":
                task = bash(
                    executor=executor,
                    name=node_name,
                    script=node_data["script"],
                    inputs=_gen_input_fetchers(tasks, node_data),
                    outputs=node_data.get("outputs", {}),
                )
            elif node_type == "parameter":
                task = parameter(name=node_name, value=node_data["default"])
            else:
                raise Exception(f"Unknown node type: {node_type}")
            task.set_name(node_name)
            task.add_done_callback(
                lambda fut: logger.debug(f"task '{fut.get_name()}' has finished")
            )
            tasks[node_name] = task

        return tasks.values()

    def render(self):
        self._dag.render()
