# Data Sources Directory

This directory contains all data source configuration files and sample data for Digital Life Wrapped.

## Directory Structure

```
sources/
├── README.md                    # This file
├── demo_config.yaml             # Demo configuration with test data
├── data_sources.yaml            # Main configuration file
├── data_sources_template.yaml   # Template for new configurations
├── my_data_sources.yaml         # Your personal configuration
└── test_data/                   # Sample test data
    ├── sample_note1.md          # Sample journal entry
    └── goals_2024.txt           # Sample goals file
```

## Configuration Files

### Quick Start
1. Copy `demo_config.yaml` to create your own config
2. Edit the paths to point to your actual data
3. Enable/disable sources as needed

### Configuration Examples

**Basic usage:**
```bash
# Create a new configuration
python main.py --create-config sources/my_config.yaml

# Use configuration for analysis
python main.py --config sources/my_config.yaml --enhanced-ingest
```

**Quick testing:**
```bash
# Test with sample data
python tools/ingest.py --config sources/demo_config.yaml
```

## Data Source Types

- **documents**: Text files, PDFs, Word docs (`.md`, `.txt`, `.pdf`, `.docx`)
- **photos**: Image directories with EXIF data (`.jpg`, `.png`, `.heic`)
- **messages**: Chat exports (WhatsApp, SMS, etc.)
- **locations**: GPS/location data (JSON, GPX, KML)
- **notes**: Structured notes and journals

## Output Location

All analysis results are saved to timestamped directories in `output/`:
- `output/enhanced_YYYYMMDD_HHMMSS/` - Enhanced ingestion results
- `output/wrapped_YYYYMMDD_HHMMSS/` - Traditional analysis results
- `output/quick_ingest_YYYYMMDD_HHMMSS/` - Quick directory ingestion

## Tips

1. **Start small**: Enable just one or two sources initially
2. **Check paths**: Make sure all file paths exist and are accessible
3. **Privacy first**: All processing is done locally - no data leaves your device
4. **Backup**: Keep copies of your configuration files