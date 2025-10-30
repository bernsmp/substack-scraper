"""
Post Analysis Module - Analyzes scraped posts to identify top performers.
"""

import pandas as pd
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import json


class PostAnalyzer:
    """Analyzer for identifying top-performing Substack posts."""

    def __init__(self, posts: List[Dict]):
        """
        Initialize the analyzer with scraped posts data.

        Args:
            posts: List of post dictionaries from the scraper
        """
        self.df = pd.DataFrame(posts)
        self._prepare_dataframe()

    def _prepare_dataframe(self):
        """Prepare and clean the dataframe for analysis."""
        if not self.df.empty:
            # Convert post_date to datetime
            if 'post_date' in self.df.columns:
                self.df['post_date'] = pd.to_datetime(self.df['post_date'], errors='coerce')

            # Calculate engagement score
            self.df['engagement_score'] = self._calculate_engagement_score()

            # Add calculated fields
            if 'post_date' in self.df.columns:
                self.df['days_since_published'] = (datetime.now() - self.df['post_date']).dt.days

    def _calculate_engagement_score(self) -> pd.Series:
        """
        Calculate a composite engagement score for each post.

        Returns:
            Series with engagement scores
        """
        # Normalize different metrics and combine them
        score = pd.Series(0, index=self.df.index)

        if 'reactions_count' in self.df.columns:
            reactions_normalized = self.df['reactions_count'] / (self.df['reactions_count'].max() + 1)
            score += reactions_normalized * 0.6  # 60% weight to reactions

        if 'comments_count' in self.df.columns:
            comments_normalized = self.df['comments_count'] / (self.df['comments_count'].max() + 1)
            score += comments_normalized * 0.4  # 40% weight to comments

        return score * 100  # Scale to 0-100

    def get_top_posts(self, n: int = 10, metric: str = 'engagement_score') -> pd.DataFrame:
        """
        Get top N posts by a specified metric.

        Args:
            n: Number of top posts to return
            metric: Metric to sort by ('engagement_score', 'reactions_count', 'comments_count')

        Returns:
            DataFrame with top posts
        """
        if metric not in self.df.columns:
            raise ValueError(f"Metric '{metric}' not found in data")

        return self.df.nlargest(n, metric)[['title', 'post_date', 'url',
                                            'reactions_count', 'comments_count',
                                            'engagement_score', 'type']]

    def get_posts_by_timeframe(self, days: int = 30) -> pd.DataFrame:
        """
        Get posts from the last N days.

        Args:
            days: Number of days to look back

        Returns:
            DataFrame with recent posts
        """
        if 'post_date' not in self.df.columns:
            return self.df

        cutoff_date = datetime.now() - timedelta(days=days)
        recent_posts = self.df[self.df['post_date'] >= cutoff_date]

        return recent_posts.sort_values('engagement_score', ascending=False)

    def get_statistics(self) -> Dict:
        """
        Get overall statistics about the publication's posts.

        Returns:
            Dictionary with statistics
        """
        stats = {
            'total_posts': len(self.df),
            'date_range': {},
            'engagement_metrics': {},
            'content_types': {},
            'posting_frequency': {}
        }

        if not self.df.empty:
            # Date range
            if 'post_date' in self.df.columns:
                stats['date_range'] = {
                    'earliest_post': str(self.df['post_date'].min()),
                    'latest_post': str(self.df['post_date'].max()),
                    'days_active': (self.df['post_date'].max() - self.df['post_date'].min()).days
                }

            # Engagement metrics
            if 'reactions_count' in self.df.columns:
                stats['engagement_metrics']['reactions'] = {
                    'total': int(self.df['reactions_count'].sum()),
                    'average': float(self.df['reactions_count'].mean()),
                    'median': float(self.df['reactions_count'].median()),
                    'max': int(self.df['reactions_count'].max())
                }

            if 'comments_count' in self.df.columns:
                stats['engagement_metrics']['comments'] = {
                    'total': int(self.df['comments_count'].sum()),
                    'average': float(self.df['comments_count'].mean()),
                    'median': float(self.df['comments_count'].median()),
                    'max': int(self.df['comments_count'].max())
                }

            # Content types
            if 'type' in self.df.columns:
                stats['content_types'] = self.df['type'].value_counts().to_dict()

            # Posting frequency
            if 'post_date' in self.df.columns and len(self.df) > 1:
                self.df_sorted = self.df.sort_values('post_date')
                days_between_posts = self.df_sorted['post_date'].diff().dt.days.dropna()
                stats['posting_frequency'] = {
                    'average_days_between_posts': float(days_between_posts.mean()),
                    'posts_per_month': len(self.df) / (stats['date_range']['days_active'] / 30) if stats['date_range'].get('days_active') else 0
                }

        return stats

    def identify_viral_posts(self, percentile: float = 90) -> pd.DataFrame:
        """
        Identify posts that performed exceptionally well (viral).

        Args:
            percentile: Percentile threshold for viral classification (default 90th)

        Returns:
            DataFrame with viral posts
        """
        threshold = self.df['engagement_score'].quantile(percentile / 100)
        viral_posts = self.df[self.df['engagement_score'] >= threshold]

        return viral_posts.sort_values('engagement_score', ascending=False)[
            ['title', 'post_date', 'url', 'reactions_count', 'comments_count', 'engagement_score']
        ]

    def export_to_csv(self, filename: str = 'substack_analysis.csv'):
        """
        Export the analysis results to CSV.

        Args:
            filename: Output CSV filename
        """
        export_df = self.df.sort_values('engagement_score', ascending=False)
        export_df.to_csv(filename, index=False)
        print(f"Analysis exported to {filename}")

    def export_to_json(self, filename: str = 'substack_analysis.json'):
        """
        Export the analysis results to JSON.

        Args:
            filename: Output JSON filename
        """
        # Convert DataFrame to dict and handle datetime serialization
        export_data = {
            'posts': json.loads(self.df.to_json(orient='records', date_format='iso')),
            'statistics': self.get_statistics(),
            'top_10_posts': json.loads(
                self.get_top_posts(10).to_json(orient='records', date_format='iso')
            )
        }

        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)

        print(f"Analysis exported to {filename}")

    def generate_report(self) -> str:
        """
        Generate a text report of the analysis.

        Returns:
            Formatted report string
        """
        stats = self.get_statistics()
        top_posts = self.get_top_posts(5)

        report = []
        report.append("=" * 60)
        report.append("SUBSTACK PUBLICATION ANALYSIS REPORT")
        report.append("=" * 60)
        report.append("")

        # Overview
        report.append("OVERVIEW")
        report.append("-" * 30)
        report.append(f"Total Posts Analyzed: {stats['total_posts']}")

        if stats['date_range']:
            report.append(f"Date Range: {stats['date_range']['earliest_post'][:10]} to {stats['date_range']['latest_post'][:10]}")
            report.append(f"Days Active: {stats['date_range']['days_active']}")

        report.append("")

        # Engagement Summary
        if stats['engagement_metrics']:
            report.append("ENGAGEMENT SUMMARY")
            report.append("-" * 30)

            if 'reactions' in stats['engagement_metrics']:
                reactions = stats['engagement_metrics']['reactions']
                report.append(f"Total Reactions: {reactions['total']:,}")
                report.append(f"Average Reactions per Post: {reactions['average']:.1f}")
                report.append(f"Highest Reactions on a Post: {reactions['max']:,}")

            if 'comments' in stats['engagement_metrics']:
                comments = stats['engagement_metrics']['comments']
                report.append(f"Total Comments: {comments['total']:,}")
                report.append(f"Average Comments per Post: {comments['average']:.1f}")
                report.append(f"Highest Comments on a Post: {comments['max']:,}")

            report.append("")

        # Top Posts
        report.append("TOP 5 POSTS BY ENGAGEMENT")
        report.append("-" * 30)

        for idx, row in top_posts.iterrows():
            report.append(f"\n{top_posts.index.get_loc(idx) + 1}. {row['title']}")
            report.append(f"   Date: {row['post_date'].strftime('%Y-%m-%d') if pd.notna(row['post_date']) else 'N/A'}")
            report.append(f"   Reactions: {row['reactions_count']:.0f} | Comments: {row['comments_count']:.0f}")
            report.append(f"   Engagement Score: {row['engagement_score']:.1f}/100")
            if row['url']:
                report.append(f"   URL: {row['url']}")

        report.append("")
        report.append("=" * 60)

        return "\n".join(report)