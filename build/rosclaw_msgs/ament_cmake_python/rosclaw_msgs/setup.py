from setuptools import find_packages
from setuptools import setup

setup(
    name='rosclaw_msgs',
    version='0.0.1',
    packages=find_packages(
        include=('rosclaw_msgs', 'rosclaw_msgs.*')),
)
