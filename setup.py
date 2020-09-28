#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""The setup script."""

from setuptools import setup, find_packages

with open("README.rst") as readme_file:
    readme = readme_file.read()

with open("CHANGELOG.rst") as changes_file:
    changes = changes_file.read()

requirements = ["graphviz"]

setup(
    author="Julien Capul",
    author_email="julien.capul@cea.fr",
    classifiers=[
        "Development Status :: 2 - Pre-Alpha",
        "Intended Audience :: End Users/Desktop",
        "Natural Language :: English",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: Implementation :: CPython",
    ],
    description="User-friendly HPC job execution tool",
    entry_points={"console_scripts": ["asyncflow=asyncflow.cli.cli:asyncflow"]},
    python_requires=">=3.8",
    install_requires=requirements,
    # setup_requires=['wheel'],
    long_description=readme + "\n\n" + changes,
    include_package_data=True,
    keywords="asyncflow",
    name="asyncflow",
    packages=find_packages(include=["asyncflow"]),
    version="0.1.0",
    zip_safe=False,
)
