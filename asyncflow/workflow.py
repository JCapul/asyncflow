# -*- coding: utf-8 -*-

import asyncio
import logging

from asyncflow.dag import Dag
from asyncflow.tasks.factory import task_factory

logger = logging.getLogger(__name__)


async def fetch_from(task, output_name):
    """
    Await for 'task' and return the requested output
    """
    outputs = await task
    return outputs[output_name]


class Workflow:
    """
    Schedule a DAG of tasks within asyncio
    """

    def __init__(self, dag_dict):
        self._dag = Dag(dag_dict)

    async def run_through(self, ctx, node):
        node_list = self._dag.sorted_through(node)
        await self.run(ctx, node_list)

    async def run_until(self, ctx, node):
        node_list = self._dag.sorted_until(node)
        await self.run(ctx, node_list)
          
    async def run(self, ctx, node_list=None):
        """
        Spawn tasks and wait for their completion
        """
        if not node_list:
            node_list = self._dag.sorted()

        logger.debug("scheduling workflow for execution")
        tasks = self._spawn_tasks(ctx, node_list)
        done, pending = await asyncio.wait(tasks)
        assert not pending
        logger.debug(
            f"workflow has finished (tasks executed: {[t.get_name() for t in done]})"
        )

    def _spawn_tasks(self, ctx, node_list):
        """
        Generate and schedule asyncio Tasks from all Dag tasks topologically sorted
        """
        tasks = dict()

        def _gen_input_fetchers(tasks, node_inputs):
            ret = {}
            for input_name, input_info in node_inputs.items():
                parent_task, parent_port = input_info.split(".")
                ret[input_name] = fetch_from(tasks[parent_task], parent_port)
            return ret

        for node_name in node_list:
            node = self._dag.get(node_name)
            task = task_factory(ctx, node, inputs=_gen_input_fetchers(tasks, node.inputs))
            task.set_name(node.name)
            task.add_done_callback(
                lambda fut: logger.debug(f"task '{fut.get_name()}' has finished")
            )
            tasks[node.name] = task

        return tasks.values()

    def render(self):
        self._dag.render()
