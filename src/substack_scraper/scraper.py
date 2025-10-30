"""
Substack Scraper Module - Handles web scraping of Substack publications.
"""

import time
import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential
from ratelimit import limits, sleep_and_retry
from tqdm import tqdm


class SubstackScraper:
    """Scraper for extracting posts and engagement data from Substack publications."""

    def __init__(self, publication_url: str, delay_between_requests: float = 1.0):
        """
        Initialize the scraper for a specific Substack publication.

        Args:
            publication_url: Base URL of the Substack publication (e.g., 'https://example.substack.com')
            delay_between_requests: Delay in seconds between requests to be respectful
        """
        self.base_url = publication_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.delay = delay_between_requests

    @sleep_and_retry
    @limits(calls=10, period=60)  # 10 calls per minute
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def _make_request(self, url: str) -> requests.Response:
        """
        Make a rate-limited request with retry logic.

        Args:
            url: URL to request

        Returns:
            Response object
        """
        response = self.session.get(url)
        response.raise_for_status()
        time.sleep(self.delay)
        return response

    def get_archive_posts(self, limit: Optional[int] = None) -> List[Dict]:
        """
        Get all posts from the publication's archive.

        Args:
            limit: Maximum number of posts to fetch (None for all)

        Returns:
            List of dictionaries containing post data
        """
        posts = []
        offset = 0
        batch_size = 12  # Substack typically loads 12 posts at a time

        with tqdm(desc="Fetching posts", unit="posts") as pbar:
            while True:
                # Substack archive API endpoint
                api_url = f"{self.base_url}/api/v1/archive?sort=new&search=&offset={offset}&limit={batch_size}"

                try:
                    response = self._make_request(api_url)
                    data = response.json()

                    if not data or len(data) == 0:
                        break

                    for post_data in data:
                        post = self._extract_post_info(post_data)
                        posts.append(post)
                        pbar.update(1)

                        if limit and len(posts) >= limit:
                            return posts[:limit]

                    offset += batch_size

                except Exception as e:
                    print(f"Error fetching archive page at offset {offset}: {e}")
                    break

        return posts

    def _extract_post_info(self, post_data: Dict) -> Dict:
        """
        Extract relevant information from post data.

        Args:
            post_data: Raw post data from API

        Returns:
            Cleaned post information
        """
        return {
            'id': post_data.get('id'),
            'title': post_data.get('title', ''),
            'subtitle': post_data.get('subtitle', ''),
            'slug': post_data.get('slug', ''),
            'post_date': post_data.get('post_date', ''),
            'audience': post_data.get('audience', 'everyone'),
            'type': post_data.get('type', 'newsletter'),
            'comments_count': post_data.get('comment_count', 0),
            'reactions_count': post_data.get('reactions', {}).get('❤', 0) if isinstance(post_data.get('reactions'), dict) else 0,
            'url': f"{self.base_url}/p/{post_data.get('slug', '')}" if post_data.get('slug') else None,
            'is_podcast': post_data.get('podcast_url') is not None,
            'word_count': post_data.get('wordcount', 0),
            'post_preview': post_data.get('description', '')[:200] if post_data.get('description') else '',
        }

    def get_post_details(self, post_url: str) -> Dict:
        """
        Get detailed information about a specific post including full engagement metrics.

        Args:
            post_url: URL of the post

        Returns:
            Detailed post information
        """
        try:
            response = self._make_request(post_url)
            soup = BeautifulSoup(response.text, 'html.parser')

            # Extract additional metrics from the post page
            details = {
                'url': post_url,
                'likes_count': self._extract_likes(soup),
                'comments_count': self._extract_comments_count(soup),
                'reading_time': self._extract_reading_time(soup),
                'is_paid': self._check_if_paid_content(soup),
            }

            return details

        except Exception as e:
            print(f"Error fetching post details for {post_url}: {e}")
            return {}

    def _extract_likes(self, soup: BeautifulSoup) -> int:
        """Extract likes/reactions count from post page."""
        try:
            # Look for likes button or reaction count
            likes_element = soup.find('button', {'class': lambda x: x and 'like-button' in x})
            if likes_element:
                likes_text = likes_element.get_text(strip=True)
                # Extract number from text like "123 likes"
                import re
                match = re.search(r'(\d+)', likes_text)
                if match:
                    return int(match.group(1))
        except Exception:
            pass
        return 0

    def _extract_comments_count(self, soup: BeautifulSoup) -> int:
        """Extract comments count from post page."""
        try:
            # Look for comments section or count
            comments_element = soup.find('a', href=lambda x: x and '#comments' in x)
            if comments_element:
                comments_text = comments_element.get_text(strip=True)
                import re
                match = re.search(r'(\d+)', comments_text)
                if match:
                    return int(match.group(1))
        except Exception:
            pass
        return 0

    def _extract_reading_time(self, soup: BeautifulSoup) -> str:
        """Extract estimated reading time from post."""
        try:
            # Look for reading time indicator
            time_element = soup.find('span', text=lambda x: x and 'min read' in x if x else False)
            if time_element:
                return time_element.get_text(strip=True)
        except Exception:
            pass
        return "Unknown"

    def _check_if_paid_content(self, soup: BeautifulSoup) -> bool:
        """Check if the post is for paid subscribers only."""
        try:
            # Look for paywall indicators
            paywall_elements = soup.find_all(text=lambda x: x and 'paid subscriber' in x.lower() if x else False)
            return len(paywall_elements) > 0
        except Exception:
            pass
        return False

    def scrape_publication(self, max_posts: Optional[int] = None) -> List[Dict]:
        """
        Main method to scrape a Substack publication.

        Args:
            max_posts: Maximum number of posts to scrape

        Returns:
            List of all posts with their engagement metrics
        """
        print(f"Starting to scrape {self.base_url}...")

        # Get all posts from archive
        posts = self.get_archive_posts(limit=max_posts)

        print(f"\nFound {len(posts)} posts. Fetching detailed metrics...")

        # Enrich with detailed metrics (optional - can be slow for many posts)
        # Uncomment if you need detailed per-post metrics
        # for post in tqdm(posts, desc="Fetching details"):
        #     if post.get('url'):
        #         details = self.get_post_details(post['url'])
        #         post.update(details)

        return posts