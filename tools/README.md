# Tools Directory

This directory contains specialized command-line tools for Digital Life Wrapped.

## Available Tools

### ingest.py - Enhanced Data Ingestion

A powerful CLI tool for context-efficient data ingestion that creates LLM-optimized summaries.

**Quick Start:**
```bash
# From project root:
cd you-wrapped

# Create a configuration
python tools/ingest.py --create-config sources/my_data.yaml

# Edit sources/my_data.yaml with your data paths, then:
python tools/ingest.py --config sources/my_data.yaml

# Quick ingestion of a directory
python tools/ingest.py --directory ~/Documents --source-type documents
```

**Output:**
- Creates timestamped directories in `../output/`
- Generates 6 different output formats:
  - JSON: Complete structured data
  - LLM Context: Optimized text for AI analysis
  - Markdown: Human-readable reports
  - CSV: Data for spreadsheet analysis

**Features:**
- Smart content summarization
- Temporal pattern detection
- Theme extraction from text
- Context size optimization (≤8K tokens)
- Multiple export formats

**vs main.py:**
- `tools/ingest.py`: Specialized for context-efficient ingestion
- `main.py`: Full analysis with traditional Digital Life Wrapped reports

## Running Tools

All tools should be run from the project root directory:

```bash
# Correct - from project root
python tools/ingest.py --help

# Incorrect - from tools directory
cd tools && python ingest.py --help  # Path issues
```

This ensures proper relative paths to `sources/` and `output/` directories.