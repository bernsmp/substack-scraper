"""
Command-line interface for the Substack Scraper.
"""

import click
import json
from pathlib import Path
from .scraper import SubstackScraper
from .analyzer import PostAnalyzer


@click.command()
@click.argument('publication_url', help='URL of the Substack publication to scrape')
@click.option('--max-posts', '-m', default=50, help='Maximum number of posts to scrape (default: 50)')
@click.option('--output-format', '-f', type=click.Choice(['csv', 'json', 'both']), default='both',
              help='Output format for results (default: both)')
@click.option('--output-dir', '-o', default='.', help='Output directory for results (default: current directory)')
@click.option('--delay', '-d', default=1.0, help='Delay between requests in seconds (default: 1.0)')
@click.option('--report', '-r', is_flag=True, help='Generate and display analysis report')
def main(publication_url, max_posts, output_format, output_dir, delay, report):
    """
    Scrape and analyze top posts from a Substack publication.

    Example usage:
        substack-scraper https://example.substack.com --max-posts 100 --report
    """
    click.echo(f"Starting Substack scraper for: {publication_url}")
    click.echo(f"Maximum posts to fetch: {max_posts}")

    # Initialize scraper
    scraper = SubstackScraper(publication_url, delay_between_requests=delay)

    # Scrape posts
    click.echo("\nFetching posts...")
    posts = scraper.scrape_publication(max_posts=max_posts)

    if not posts:
        click.echo("No posts found. Please check the URL and try again.")
        return

    click.echo(f"\nSuccessfully scraped {len(posts)} posts!")

    # Analyze posts
    click.echo("\nAnalyzing posts...")
    analyzer = PostAnalyzer(posts)

    # Create output directory if it doesn't exist
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    # Export results based on format
    if output_format in ['csv', 'both']:
        csv_file = output_path / 'substack_analysis.csv'
        analyzer.export_to_csv(str(csv_file))
        click.echo(f"CSV results saved to: {csv_file}")

    if output_format in ['json', 'both']:
        json_file = output_path / 'substack_analysis.json'
        analyzer.export_to_json(str(json_file))
        click.echo(f"JSON results saved to: {json_file}")

    # Generate and display report if requested
    if report:
        click.echo("\n" + analyzer.generate_report())

    # Show top 5 posts summary
    click.echo("\nTop 5 Posts by Engagement:")
    click.echo("-" * 60)
    top_posts = analyzer.get_top_posts(5)
    for idx, row in top_posts.iterrows():
        click.echo(f"{idx + 1}. {row['title'][:60]}...")
        click.echo(f"   Reactions: {row['reactions_count']:.0f} | Comments: {row['comments_count']:.0f} | Score: {row['engagement_score']:.1f}")

    click.echo("\nScraping complete!")


if __name__ == '__main__':
    main()