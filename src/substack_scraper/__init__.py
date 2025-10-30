"""
Substack Scraper - A tool to extract and analyze top posts from Substack publications.
"""

__version__ = "0.1.0"
__author__ = "Your Name"

from .scraper import SubstackScraper
from .analyzer import PostAnalyzer

__all__ = ["SubstackScraper", "PostAnalyzer"]