from setuptools import setup, find_packages

setup(
    name="leafcode",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "groq>=0.11.0",
        "rich>=13.7.0",
        "prompt_toolkit>=3.0.43",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "leafcode=leafcode.cli:main",
        ],
    },
)
