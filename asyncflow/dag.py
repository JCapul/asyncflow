# -*- coding: utf-8 -*-

import logging
from collections import defaultdict
from itertools import zip_longest


logger = logging.getLogger(__name__)


class DagError(Exception):
    pass


class DagNode:
    def __init__(self, name, node_dict):
        self._name = name
        self._type = node_dict["type"]
        self._properties = node_dict.get("properties", {})
        self._inputs = node_dict.get("inputs", {})
        self._outputs = node_dict.get("outputs", {})

    @property
    def name(self):
        return self._name

    @property
    def type(self):
        return self._type

    @property
    def properties(self):
        return self._properties

    @property
    def inputs(self):
        return self._inputs

    @property
    def outputs(self):
        return self._outputs

    def __str__(self):
        return f"Node {self._name} ({self._type})"


class Dag:
    """
    Direct acycling graph of tasks

    Manages topological sorting
    """

    def __init__(self, dag_dict):
        self._parents = defaultdict(set)
        self._children = defaultdict(set)
        self._sorted = []
        self._nodes = self._validate(dag_dict["nodes"])

    def _validate(self, nodes_dict):
        """
        Validate a dictionnary containing a dag representation

        Each key is a distinc node.

        Checks:
        - node has required 'type' attribute
        - node has no other attribute than 'type', 'properties', 'inputs' and 'outputs'
        - inputs info are properly formatted (a dot separating the parent node and the output name)
        - parent node exists
        - output in parent node exists

        Also construct ahead adjacency lists for sorting algos

        NOTE: presence of cycle is checked upon topological sorting
        """
        for n_name, n_attrs in nodes_dict.items():
            if "type" not in n_attrs:
                raise DagError(f"node '{n_name}' has no type defined")
            for attr in n_attrs:
                if attr not in ("type", "properties", "inputs", "outputs"):
                    raise DagError(f"node has unknown attribute '{attr}'")
            inputs = n_attrs.get("inputs", {})
            for i in inputs.values():
                i_info = i.split(".")
                if len(i_info) != 2:
                    raise DagError(
                        f"wrong formatting of inputs in node '{n_name}': {inputs}"
                    )
                parent_name, output = i_info
                if parent_name not in nodes_dict:
                    raise DagError(
                        f"parent node '{parent_name}' of node '{n_name}' does not exist"
                    )
                if output not in nodes_dict[parent_name].get("outputs", {}):
                    raise DagError(
                        f"output '{output}' in parent node '{parent_name}' of node '{n_name}' does not exist"
                    )
                self._parents[n_name].add(parent_name)
                self._children[parent_name].add(n_name)

        return nodes_dict

    def _recur_sort_downstream(self, node, result, visited=None, recursion_stack=None):

        visited = visited if visited is not None else set()
        recursion_stack = recursion_stack if recursion_stack is not None else set()

        visited.add(node)
        recursion_stack.add(node)

        for child_node in self._children[node]:
            if child_node in recursion_stack:
                raise DagError(f"cycle detected, node '{child_node}' involved")
            if child_node not in visited:
                self._recur_sort_downstream(
                    child_node, result, visited, recursion_stack
                )

        recursion_stack.remove(node)
        result.insert(0, node)

    def _recur_sort_upstream(self, node, result, visited=None, recursion_stack=None):

        visited = visited if visited is not None else set()
        recursion_stack = recursion_stack if recursion_stack is not None else set()

        visited.add(node)
        recursion_stack.add(node)

        for parent_node in self._parents[node]:
            if parent_node in recursion_stack:
                raise DagError(f"cycle detected, node '{parent_node}' involved")
            if parent_node not in visited:
                self._recur_sort_upstream(parent_node, result, visited, recursion_stack)

        recursion_stack.remove(node)
        result.append(node)

    def sorted(self):
        """
        Returns a list of topologically sorted nodes
        """
        if not self._sorted:
            visited = set()

            for node in self._nodes:
                if node not in visited:
                    self._recur_sort_upstream(
                        node, result=self._sorted, visited=visited
                    )

        logger.debug(f"output from full dag topological sort: {self._sorted}")
        return self._sorted

    def sorted_until(self, node):
        """
        Returns a list of topologically sorted nodes upstream of the specified node (included)
        """
        if node not in self._nodes:
            raise DagError(f"node '{node}' not found")
        result = []
        self._recur_sort_upstream(node, result)
        logger.debug(
            f"output from dag topological sort upstream of node '{node}': {result}"
        )
        return result

    def sorted_through(self, node):
        """
        Returns a list of topologically sorted nodes required to execute
        the minimal portion of the dag that runs through the specified node
        """
        if node not in self._nodes:
            raise DagError(f"node '{node}' not found")

        # first, get all downstream nodes of 'node'
        downstream_nodes = []
        self._recur_sort_downstream(node, downstream_nodes)

        # then for each downstream node, get all upstream nodes sorted
        visited = set()
        result = []
        for node in downstream_nodes:
            self._recur_sort_upstream(node, result, visited)

        logger.debug(
            f"output from dag topological sort through node '{node}': {result}"
        )
        return result

    def get(self, node_name):
        """
        Returns the node data identified by node_name
        """
        return DagNode(node_name, self._nodes[node_name])

    def render(self):
        from graphviz import Digraph

        g = Digraph(
            "G",
            filename="dag",
            node_attr={"shape": "none", "margin": "0"},
            graph_attr={"rankdir": "LR"},
        )
        g.attr(compound="true")

        edges = set()

        for name, props in self._nodes.items():
            inputs = props.get("inputs", {})
            g.node(
                name,
                label=_make_node_html(
                    name, props["type"], inputs, props.get("outputs", {})
                ),
            )

            for i_name, i_val in inputs.items():
                src, port = i_val.split(".")
                edge = (src + ":" + port, name + ":" + i_name)
                if edge not in edges:
                    edges.add(edge)
                    g.edge(*edge)

        g.view()


def _make_node_html(label, type, inputs, outputs):
    """
    HTML rendering of a node for graphviz
    """

    n_rows = max(len(inputs), len(outputs))

    header = '<<TABLE BORDER="1" CELLBORDER="1" CELLSPACING="3" CELLPADDING="4" PORT="table">'
    footer = "</TABLE>>"

    first_row = """
    <TR>
        <TD PORT="{port_in}">{port_in_formatted}</TD>
        <TD ROWSPAN="{n_rows}" PORT="task"><B>{task}</B></TD>
        <TD PORT="{port_out}">{port_out_formatted}</TD>
    </TR>
    """

    other_row = """
    <TR>
        <TD PORT="{port_in}">{port_in_formatted}</TD>
        <TD PORT="{port_out}">{port_out_formatted}</TD>
    </TR>
    """

    s = header

    if not inputs and not outputs:
        s += first_row.format(
            port_in="",
            port_in_formatted="",
            port_out="",
            port_out_formatted="",
            n_rows=1,
            task=label,
        )
        s += footer
        return s

    for i, ports_val in enumerate(zip_longest(inputs, outputs, fillvalue="")):
        in_val, out_val = ports_val
        in_val_formatted = (
            f'<FONT POINT-SIZE="10.0">{in_val}</FONT>' if in_val else in_val
        )
        out_val_formatted = (
            f'<FONT POINT-SIZE="10.0">{out_val}</FONT>' if out_val else out_val
        )
        if i == 0:
            s += first_row.format(
                port_in=in_val,
                port_in_formatted=in_val_formatted,
                port_out=out_val,
                port_out_formatted=out_val_formatted,
                n_rows=n_rows,
                task=label,
            )
        else:
            s += other_row.format(
                port_in=in_val,
                port_in_formatted=in_val_formatted,
                port_out=out_val,
                port_out_formatted=out_val_formatted,
            )

    s += footer

    return s
