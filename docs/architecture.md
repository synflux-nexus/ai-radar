# AI Radar — System Architecture

## Overview

AI Radar is an automated AI intelligence collection and discovery platform.

The system collects information from trusted sources, normalizes content, removes duplicates, categorizes signals, and prepares them for discovery.

## Architecture

```text
                  DATA SOURCES
          RSS Feeds / APIs / GitHub
                       |
                       v
                DATA COLLECTORS
                 Python Workers
                       |
                       v
                NORMALIZATION
          Unified Article / Signal Schema
                       |
                       v
                DEDUPLICATION
             URL / Content Hash
                       |
                       v
                CATEGORIZATION
          Models / Research / Hardware
          Compilers / Performance / News
                       |
                       v
                  STORAGE
                JSON / SQLite
                       |
                       v
                PRESENTATION
              AI Radar Dashboard
```

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12+ |
| Collection | RSS / REST APIs |
| Data Processing | Python |
| Storage | JSON initially, SQLite later |
| Scheduling | GitHub Actions |
| Frontend | HTML / CSS / JavaScript |
| Hosting | GitHub Pages |

## Core Modules

- `collectors/` — Fetch information from external sources
- `normalizers/` — Convert content into a unified schema
- `dedup/` — Detect duplicate articles
- `categorizer/` — Classify collected signals
- `storage/` — Persist collected data
- `web/` — Present intelligence through a dashboard

## Signal Data Model

Each collected item should contain:

- `id`
- `title`
- `url`
- `source`
- `category`
- `summary`
- `published_at`
- `collected_at`
- `tags`

## Automation

GitHub Actions will periodically:

1. Collect new information.
2. Normalize and validate records.
3. Remove duplicates.
4. Update the data repository.
5. Publish updated data for the dashboard.

## Development Principles

- Prefer official APIs and RSS feeds.
- Keep collectors modular and independently testable.
- Never commit API keys or secrets.
- Preserve source URLs and publication timestamps.
- Make collection processes repeatable and observable.

## Development Roadmap

- [ ] Phase 1: Repository and architecture
- [ ] Phase 2: RSS collectors
- [ ] Phase 3: Normalization and deduplication
- [ ] Phase 4: Automated collection
- [ ] Phase 5: Intelligence dashboard
- [ ] Phase 6: AI-powered summarization and ranking
