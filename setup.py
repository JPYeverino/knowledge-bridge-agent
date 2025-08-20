from setuptools import setup, find_packages

setup(
    name="knowledge-bridge-agent",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "anthropic==0.60.0",
        "click==8.1.8",
        "pathlib==1.0.1",
    ],
    extras_require={
        "dev": [
            "pytest==8.4.1",
        ]
    },
    entry_points={
        "console_scripts": [
            "knowledge-bridge-agent=knowledge_bridge_agent.main:main",
        ],
    },
    author="Your Name",
    description="A CLI tool for processing knowledge using AI",
    python_requires=">=3.7",
)