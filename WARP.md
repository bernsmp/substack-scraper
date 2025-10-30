# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

A Python tool to scrape and analyze top posts from Substack publications based on engagement metrics. Uses web scraping (BeautifulSoup + requests) to fetch posts via Substack's archive API and performs engagement analysis with pandas.

## Development Commands

### Installation
```bash
# Install in development mode
pip install -e .

# Or install dependencies directly
pip install -r requirements.txt
```

### Running the Tool
```bash
# CLI usage
substack-scraper https://example.substack.com --max-posts 50 --report

# Python script usage
python example_usage.py https://example.substack.com
```

### Testing
No test suite currently exists. When adding tests, consider using pytest and create a `tests/` directory.

## Architecture

### Module Structure
- **`src/substack_scraper/scraper.py`**: Core scraping logic with rate limiting and retry mechanisms
  - `SubstackScraper`: Main scraper class that interfaces with Substack's archive API
  - Uses `tenacity` for retry logic with exponential backoff
  - Uses `ratelimit` for 10 requests/minute limit
  - Rate limiting is implemented at the `_make_request()` method level

- **`src/substack_scraper/analyzer.py`**: Post analysis and engagement scoring
  - `PostAnalyzer`: Takes scraped posts and calculates engagement metrics
  - Engagement score = 60% reactions + 40% comments (normalized to 0-100)
  - All analysis operations work on pandas DataFrames

- **`src/substack_scraper/cli.py`**: Click-based CLI interface
  - Entry point defined in `setup.py` as `substack-scraper` command

### Data Flow
1. `SubstackScraper.scrape_publication()` → fetches posts from archive API
2. `SubstackScraper.get_archive_posts()` → paginated API requests (12 posts per batch)
3. `PostAnalyzer` → receives list of post dictionaries, converts to DataFrame
4. Analysis methods (`get_top_posts()`, `identify_viral_posts()`, etc.) → work on DataFrame
5. Export methods → CSV/JSON output with statistics

### Key Implementation Details
- **Post fetching**: Uses Substack's undocumented `/api/v1/archive` endpoint with offset-based pagination
- **Engagement metrics**: Extracted from API response (`comment_count`, `reactions['❤']`)
- **Rate limiting**: Dual approach with both decorator-based limiting and manual delays
- **Error handling**: Try/except blocks with tqdm progress bars for user feedback

## Important Constraints

- Only works with **public** Substack publications (no authentication support)
- Cannot access paid/subscriber-only content
- Relies on Substack's archive API structure - may break if Substack changes their API
- No caching mechanism - re-scraping fetches data anew each time

## Project-Specific Patterns

### When Modifying Scraper
- Always maintain respectful rate limiting (current: 1s delay, 10 req/min)
- Test with small `max_posts` values first
- The `scrape_publication()` method has commented-out code for detailed per-post scraping - enable only if needed as it's much slower

### When Modifying Analyzer
- All analysis assumes presence of `reactions_count` and `comments_count` fields
- The engagement score calculation is in `_calculate_engagement_score()` - update weights there if needed
- Export methods handle datetime serialization automatically via `date_format='iso'`

### Adding New Features
- For new CLI options, add to `cli.py` Click decorators
- For new analysis metrics, add to `PostAnalyzer` class and update `get_statistics()`
- Keep rate limiting in mind when adding features that require additional HTTP requests
