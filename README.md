# Substack Scraper

A Python tool to scrape and analyze top posts from Substack publications based on engagement metrics.

## Features

- **Web Scraping**: Fetches posts from any public Substack publication
- **Engagement Analysis**: Analyzes posts based on reactions and comments
- **Top Posts Identification**: Identifies viral and top-performing content
- **Multiple Export Formats**: Exports results to CSV and JSON
- **Respectful Scraping**: Implements rate limiting and delays between requests
- **Comprehensive Reports**: Generates detailed analysis reports

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd substack-scraper
```

2. Install the package:
```bash
pip install -e .
```

Or install dependencies directly:
```bash
pip install -r requirements.txt
```

## Usage

### Command Line Interface

Basic usage:
```bash
substack-scraper https://example.substack.com
```

With options:
```bash
# Scrape 100 posts and generate a report
substack-scraper https://example.substack.com --max-posts 100 --report

# Export only to CSV with custom output directory
substack-scraper https://example.substack.com -f csv -o ./results

# Adjust delay between requests (be respectful!)
substack-scraper https://example.substack.com --delay 2.0
```

### Python API

```python
from substack_scraper import SubstackScraper, PostAnalyzer

# Initialize scraper
scraper = SubstackScraper('https://example.substack.com')

# Scrape posts
posts = scraper.scrape_publication(max_posts=50)

# Analyze posts
analyzer = PostAnalyzer(posts)

# Get top 10 posts
top_posts = analyzer.get_top_posts(10)
print(top_posts)

# Generate statistics
stats = analyzer.get_statistics()
print(f"Total posts: {stats['total_posts']}")
print(f"Average reactions: {stats['engagement_metrics']['reactions']['average']}")

# Export results
analyzer.export_to_csv('results.csv')
analyzer.export_to_json('results.json')

# Generate report
report = analyzer.generate_report()
print(report)
```

## Output Formats

### CSV Export
The CSV file contains all posts with the following columns:
- `title`: Post title
- `subtitle`: Post subtitle
- `post_date`: Publication date
- `url`: Direct link to the post
- `reactions_count`: Number of reactions/likes
- `comments_count`: Number of comments
- `engagement_score`: Calculated engagement score (0-100)
- `type`: Content type (newsletter, podcast, etc.)
- `audience`: Audience type (everyone, paid, etc.)
- `word_count`: Approximate word count

### JSON Export
The JSON file contains:
- All posts with their metadata
- Overall statistics
- Top 10 posts by engagement

### Analysis Report
The text report includes:
- Publication overview
- Engagement summary
- Top posts by engagement
- Posting frequency analysis

## Engagement Score Calculation

The engagement score is calculated as a weighted combination of:
- **Reactions/Likes** (60% weight): Normalized count of reactions
- **Comments** (40% weight): Normalized count of comments

Score ranges from 0-100, where 100 represents the highest engagement.

## Rate Limiting and Ethics

This tool implements several measures to ensure respectful scraping:
- Default 1-second delay between requests
- Rate limiting to 10 requests per minute
- Retry logic with exponential backoff
- User-Agent header to identify as a browser

**Important**: Always respect the website's robots.txt and terms of service. Use this tool responsibly and avoid overwhelming servers with requests.

## Limitations

- Only works with public Substack publications
- Cannot access paid/subscriber-only content
- Engagement metrics may vary based on what's publicly visible
- Some metrics might not be available for all posts

## Example Output

```
============================================================
SUBSTACK PUBLICATION ANALYSIS REPORT
============================================================

OVERVIEW
------------------------------
Total Posts Analyzed: 150
Date Range: 2023-01-01 to 2024-10-29
Days Active: 667

ENGAGEMENT SUMMARY
------------------------------
Total Reactions: 12,543
Average Reactions per Post: 83.6
Highest Reactions on a Post: 892

Total Comments: 3,201
Average Comments per Post: 21.3
Highest Comments on a Post: 156

TOP 5 POSTS BY ENGAGEMENT
------------------------------

1. The Ultimate Guide to Writing
   Date: 2024-09-15
   Reactions: 892 | Comments: 156
   Engagement Score: 95.2/100
   URL: https://example.substack.com/p/ultimate-guide

2. Why I Quit Social Media
   Date: 2024-08-03
   Reactions: 743 | Comments: 98
   Engagement Score: 87.4/100
   URL: https://example.substack.com/p/quit-social-media

[...]
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is provided for educational purposes. Please ensure you comply with Substack's terms of service when using this tool.

## Disclaimer

This tool is not affiliated with or endorsed by Substack. Use at your own risk and always respect website policies and rate limits.