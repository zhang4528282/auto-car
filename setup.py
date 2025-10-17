from setuptools import setup, find_packages

setup(
    name='auto_car',
    version='0.1.0',
    package_dir={'': 'src'},
    packages=find_packages(where='src'),
    include_package_data=True,
    install_requires=[],
    extras_require={
        'vision': [
            'opencv-python-headless',
            'tflite-runtime',
            'numpy'
        ],
        'hardware': [
            'gpiozero',
            'RPi.GPIO',
            'pyserial'
        ],
        'speech': [
            'vosk',
            'sounddevice; platform_system!="Windows"',
            'pyaudio; platform_system=="Windows"'
        ],
        'webrtc': [
            'aiohttp',
            'aiortc',
            'av'
        ],
        'dev': [
            'pytest',
            'flake8'
        ]
    }
)
