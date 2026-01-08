"""Setup script for MathQuest."""
from setuptools import setup, find_packages

# Use pyproject.toml for configuration
setup(
    packages=find_packages(include=["mathquest*"]),
)
