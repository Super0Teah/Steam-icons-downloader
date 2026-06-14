from setuptools import setup, find_packages

setup(
    name='steam-icon-downloader',
    version='1.0.0',
    packages=find_packages(),
    install_requires=[
        'pyautogui==0.9.54',
        'pygetwindow==0.0.9',
        'undetected-chromedriver==3.5.4',
        'selenium==4.15.2',
    ],
    entry_points={
        'console_scripts': [
            'steam-icon-downloader=main:main',
        ],
    },
    author='Super0Tee',
    description='Automated Steam icon downloader from SteamDB (Made by IA)',
    url='https://github.com/super0teah/steam-icons-downloader',
)
