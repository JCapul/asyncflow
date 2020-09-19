# -*- coding: utf-8 -*-

import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

import pytest


@contextmanager
def make_temp_script():
    with tempfile.TemporaryDirectory() as tmpdir:
        script_path = Path(tmpdir, "script.sh")
        with open(script_path, "w") as fd:
            fd.write("echo Running fake job script...\n")
            fd.write("sleep 1\n")
        os.chmod(script_path, 500)
        yield tmpdir, script_path.parent, script_path.name


def test_job_on_embedded_pool():
    with make_temp_script() as (tmpdir, script_dir, script_name):
        pass
