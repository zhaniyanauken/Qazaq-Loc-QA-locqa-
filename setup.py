from setuptools import setup, find_packages

setup(
    name="locqa",
    version="1.0.0",
    packages=find_packages(),
    entry_points={
        "console_scripts": [
            "locqa = locqa.cli:main",
        ],
    },
)
