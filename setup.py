
from setuptools import find_packages
import py2exe

from distutils.core import setup
import py2exe

setup(

console=['main.py'],
packages=find_packages()
)