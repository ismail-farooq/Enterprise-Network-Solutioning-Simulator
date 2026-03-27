# setup.py
from setuptools import setup, find_packages

setup(
    name="enterprise-network-simulator",
    version="1.0.0",
    author="Solutions Architect",
    description="Enterprise Network Solutioning Simulator for SD-WAN and 5G deployments",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        line.strip() for line in open("requirements.txt").readlines()
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)