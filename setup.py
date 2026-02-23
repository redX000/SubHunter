from setuptools import setup, find_packages
setup(
    name='subhunter',
    version='1.0.0',
    author='Yassine Lasraoui',
    url='https://github.com/redX000/SubHunter',
    packages=find_packages(),
    python_requires='>=3.7',
    entry_points={'console_scripts': ['subhunter=subhunter.__main__:main']},
)
