from setuptools import setup, find_packages

setup(
    name="substack-scraper",
    version="0.1.0",
    description="A tool to scrape and analyze top Substack posts by engagement",
    author="Your Name",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "beautifulsoup4>=4.12.3",
        "requests>=2.31.0",
        "pandas>=2.2.0",
        "python-dateutil>=2.8.2",
        "ratelimit>=2.2.1",
        "tenacity>=8.2.3",
        "python-dotenv>=1.0.0",
        "click>=8.1.7",
        "tqdm>=4.66.1",
    ],
    entry_points={
        "console_scripts": [
            "substack-scraper=substack_scraper.cli:main",
        ],
    },
    python_requires=">=3.8",
)