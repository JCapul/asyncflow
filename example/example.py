#!/usr/bin/env python
# -*- coding: utf-8 -*-

import logging

from asyncflow.workflow import Workflow


wf_dag = {
    "nodes": {
        "param1": {"type": "parameter", "default": "hello", "outputs": ["value"]},
        "param2": {"type": "parameter", "default": "world", "outputs": ["value"]},
        "bash1": {
            "type": "bash",
            "script": """
                res="$a $b"
                echo $c
            """,
            "inputs": {"a": "param1.value", "b": "param2.value"},
            "outputs": ["res"],
        },
        "bash2": {
            "type": "bash",
            "script": """
                final="$c ! ($d) => $e"
            """,
            "inputs": {"c": "bash1.res", "d": "param2.value", "e": "bash3.bobby"},
            "outputs": ["final"],
        },
        "bash3": {
            "type": "bash",
            "script": """
                echo $data
                bobby="$data foo"
            """,
            "inputs": {"data": "param1.value"},
            "outputs": ["bobby"]
        },
        "bash4": {
            "type": "bash",
            "script": """
                echo $res
            """,
            "inputs": {"res": "bash3.bobby"},
        },
    },
}


def main(debug=False):
    if debug:
        logging.basicConfig(level=logging.DEBUG)

    #Workflow(wf_dag).run(debug=debug)
    #Workflow(wf_dag).run_until(node="bash2", debug=debug)
    #Workflow(wf_dag).run_through(node="param1", debug=debug)
    Workflow(wf_dag).render()
        

if __name__ == "__main__":
    main(debug=True)
