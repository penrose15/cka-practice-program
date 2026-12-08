from setuptools import setup, find_packages

setup(
    name="cka",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "anthropic>=0.40.0",
        "click>=8.1.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "cka=cka.main:cli",
        ],
    },
)
