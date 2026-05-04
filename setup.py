"""
Setup script for creating Windows installer
Run: python setup.py build
Then use PyInstaller or cx_Freeze to create executable
"""

from setuptools import setup, find_packages

setup(
    name="VirtualMouse",
    version="1.0.0",
    description="Advanced Virtual Mouse using Hand Gestures",
    author="Your Name",
    packages=find_packages(),
    install_requires=[
        'opencv-python',
        'mediapipe',
        'numpy',
        'pyautogui',
        'scikit-learn',
    ],
    entry_points={
        'console_scripts': [
            'virtual-mouse=virtual_mouse_production:main',
        ],
    },
)
