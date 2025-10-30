#!/usr/bin/env python3
"""
Example usage of the Substack Scraper library.
"""

from substack_scraper import SubstackScraper, PostAnalyzer
import sys


def main():
    """
    Demonstrate how to use the Substack Scraper programmatically.
    """

    # Example Substack publication URL (replace with actual publication)
    publication_url = 'https://example.substack.com'  # Replace with actual URL

    print(f"Substack Scraper - Example Usage")
    print("=" * 60)
    print(f"Target publication: {publication_url}\n")

    try:
        # Step 1: Initialize the scraper
        print("Step 1: Initializing scraper...")
        scraper = SubstackScraper(
            publication_url=publication_url,
            delay_between_requests=1.0  # Be respectful with delays
        )

        # Step 2: Scrape posts
        print("\nStep 2: Scraping posts (this may take a while)...")
        posts = scraper.scrape_publication(max_posts=25)  # Limit to 25 for demo

        if not posts:
            print("No posts found. Please check the URL and try again.")
            return

        print(f"Successfully scraped {len(posts)} posts!")

        # Step 3: Analyze the posts
        print("\nStep 3: Analyzing posts...")
        analyzer = PostAnalyzer(posts)

        # Step 4: Display statistics
        print("\nStep 4: Generating statistics...")
        stats = analyzer.get_statistics()

        print("\n" + "=" * 60)
        print("PUBLICATION STATISTICS")
        print("=" * 60)
        print(f"Total posts analyzed: {stats['total_posts']}")

        if stats['engagement_metrics'].get('reactions'):
            reactions = stats['engagement_metrics']['reactions']
            print(f"\nReaction Statistics:")
            print(f"  - Total reactions: {reactions['total']:,}")
            print(f"  - Average per post: {reactions['average']:.1f}")
            print(f"  - Median per post: {reactions['median']:.1f}")
            print(f"  - Maximum on single post: {reactions['max']:,}")

        if stats['engagement_metrics'].get('comments'):
            comments = stats['engagement_metrics']['comments']
            print(f"\nComment Statistics:")
            print(f"  - Total comments: {comments['total']:,}")
            print(f"  - Average per post: {comments['average']:.1f}")
            print(f"  - Median per post: {comments['median']:.1f}")
            print(f"  - Maximum on single post: {comments['max']:,}")

        # Step 5: Get top posts
        print("\n" + "=" * 60)
        print("TOP 5 POSTS BY ENGAGEMENT")
        print("=" * 60)

        top_posts = analyzer.get_top_posts(5)
        for idx, row in top_posts.iterrows():
            print(f"\n{idx + 1}. {row['title'][:60]}{'...' if len(row['title']) > 60 else ''}")
            print(f"   Reactions: {row['reactions_count']:.0f}")
            print(f"   Comments: {row['comments_count']:.0f}")
            print(f"   Engagement Score: {row['engagement_score']:.1f}/100")
            if row['url']:
                print(f"   URL: {row['url']}")

        # Step 6: Identify viral posts
        print("\n" + "=" * 60)
        print("VIRAL POSTS (Top 10%)")
        print("=" * 60)

        viral_posts = analyzer.identify_viral_posts(percentile=90)
        if not viral_posts.empty:
            print(f"Found {len(viral_posts)} viral posts (top 10% by engagement):\n")
            for idx, row in viral_posts.head(3).iterrows():
                print(f"- {row['title'][:60]}{'...' if len(row['title']) > 60 else ''}")
                print(f"  Score: {row['engagement_score']:.1f}/100")
        else:
            print("No viral posts identified.")

        # Step 7: Recent posts analysis
        print("\n" + "=" * 60)
        print("RECENT POSTS (Last 30 Days)")
        print("=" * 60)

        recent_posts = analyzer.get_posts_by_timeframe(days=30)
        if not recent_posts.empty:
            print(f"Found {len(recent_posts)} posts from the last 30 days")
            print("\nTop 3 recent posts by engagement:")
            for idx, row in recent_posts.head(3).iterrows():
                print(f"- {row['title'][:60]}{'...' if len(row['title']) > 60 else ''}")
        else:
            print("No posts found in the last 30 days.")

        # Step 8: Export results
        print("\n" + "=" * 60)
        print("EXPORTING RESULTS")
        print("=" * 60)

        print("\nExporting to CSV...")
        analyzer.export_to_csv('example_results.csv')

        print("Exporting to JSON...")
        analyzer.export_to_json('example_results.json')

        print("\nGenerating full report...")
        report = analyzer.generate_report()
        with open('example_report.txt', 'w') as f:
            f.write(report)
        print("Report saved to: example_report.txt")

        print("\n" + "=" * 60)
        print("EXAMPLE COMPLETE!")
        print("=" * 60)
        print("\nCheck the following files for results:")
        print("  - example_results.csv (spreadsheet format)")
        print("  - example_results.json (structured data)")
        print("  - example_report.txt (human-readable report)")

    except Exception as e:
        print(f"\nError occurred: {e}")
        print("\nTroubleshooting tips:")
        print("1. Ensure the Substack URL is correct and publicly accessible")
        print("2. Check your internet connection")
        print("3. The publication might be blocking automated requests")
        print("4. Try increasing the delay between requests")
        sys.exit(1)


if __name__ == '__main__':
    # Check if URL was provided as command-line argument
    if len(sys.argv) > 1:
        publication_url = sys.argv[1]
        print(f"Using provided URL: {publication_url}")

    main()