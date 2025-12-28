# CLAUDE.md - Digital Life Wrapped

## Project Overview
**Digital Life Wrapped** is a privacy-first personal analytics tool that generates beautiful "Spotify Wrapped" style reports from your digital life data. It analyzes photos, messages, documents, and location data to create comprehensive year-in-review reports - all processed locally on your device.

## Project Structure
```
digital-life-wrapped/
├── main.py                 # Main CLI application entry point
├── src/
│   ├── data_sources/      # Data source collection and management
│   ├── parsers/           # Data format parsers (photos, messages, locations)
│   ├── analyzers/         # Data analysis engines (photos, text, documents, etc.)
│   ├── insights/          # Pattern detection and trend analysis
│   └── report/            # HTML report generation
├── web/                   # Frontend assets for the generated reports
├── examples/              # Sample data and usage examples
├── sources/               # Data sources and configurations
│   ├── data_sources.yaml      # Main configuration file
│   ├── demo_config.yaml       # Demo configuration with test data
│   ├── test_data/             # Sample test data
│   └── README.md              # Sources documentation
├── tools/                 # Specialized CLI tools
│   ├── ingest.py              # Enhanced ingestion CLI tool
│   └── README.md              # Tools documentation
├── output/                # Organized output by timestamped runs
├── test_sample_data.py    # Test file with sample data
├── Pipfile               # Python dependencies (pipenv)
└── TODO.md               # Project todos and roadmap
```

## Key Components

### Data Processing Pipeline
1. **Data Sources** (`src/data_sources/`): Flexible data collection system
   - `DataSourceManager`: YAML configuration management
   - `FileDataSource`: Local file and directory handlers
   - Support for notes, documents, photos, messages, locations

2. **Parsers** (`src/parsers/`): Handle different data formats
   - `PhotoParser`: EXIF data extraction from images
   - `MessageParser`: WhatsApp, iOS, Android message formats
   - `LocationParser`: GPS data from various sources

3. **Analyzers** (`src/analyzers/`): Extract insights from parsed data
   - `PhotoAnalyzer`: Photography patterns, camera usage, locations
   - `TextAnalyzer`: Communication patterns, vocabulary analysis
   - `DocumentAnalyzer`: Writing productivity, content analysis
   - `LocationAnalyzer`: Travel patterns, movement habits
   - `SentimentAnalyzer`: Mood and sentiment analysis

4. **Insights** (`src/insights/`): Advanced pattern detection
   - `PatternDetector`: Cross-data correlations
   - `TrendAnalyzer`: Temporal trend identification

5. **Report Generator** (`src/report/`): Creates beautiful HTML reports

## Development Environment

### Dependencies
- **Python 3.12** (specified in Pipfile)
- **Core Libraries**:
  - `pandas`, `numpy`: Data manipulation
  - `textblob`: Natural language processing
  - `pillow`, `exifread`: Image processing and EXIF extraction
  - `python-docx`, `pypdf2`: Document processing
  - `geopy`: Location services
  - `scipy`: Statistical analysis

### Setup Commands
```bash
# Install dependencies
pipenv install

# Run the application
pipenv run python main.py --help

# Run tests
pipenv run python test_sample_data.py
```

## Code Style and Conventions

### Linting & Type Checking
- **Flake8** configuration in [.flake8](.flake8)
- Run linting: `pipenv run flake8`
- **MyPy** configuration in [mypy.ini](mypy.ini)
- Run type checking: `pipenv run mypy --config-file=mypy.ini`

### Code Organization
- Modular architecture with clear separation of concerns
- Each data type has its own parser and analyzer
- Consistent naming conventions (snake_case for Python)
- Comprehensive docstrings and type hints

## Testing
- Main test file: [tests/test_document_analyzer.py](tests/test_document_analyzer.py)
- Run tests: `pipenv run python tests/test_document_analyzer.py`
- Tests cover: regex patterns, productivity scoring, work item validation

## Common Tasks

### Adding New Data Sources
1. Create parser in `src/parsers/new_data_parser.py`
2. Create analyzer in `src/analyzers/new_data_analyzer.py`
3. Update [main.py](main.py) to register the new components
4. Add tests for the new functionality

## Data Source Configuration

### Configuration File Method (Recommended)
```bash
# Create configuration file
pipenv run python main.py --create-config sources/my_config.yaml

# Edit sources/my_config.yaml with your data paths, then:
pipenv run python main.py --config sources/my_config.yaml

# List configured sources
pipenv run python main.py --config sources/my_config.yaml --list-sources
```

### Configuration Example
```yaml
# sources/data_sources.yaml
data_sources:
  my_notes:
    type: notes
    path: ~/Notes
    description: Notes and journal entries
    file_extensions: [".md", ".txt"]
    enabled: true

  my_photos:
    type: photos
    path: ~/Photos
    enabled: true

  whatsapp_messages:
    type: messages
    path: ~/Downloads/whatsapp_export.txt
    enabled: false  # Disabled for this analysis
```

### Legacy CLI Method
```bash
# Basic photo analysis
pipenv run python main.py --photos ./Photos

# Full analysis with all data types
pipenv run python main.py \
  --photos ./Photos \
  --messages ./messages.json \
  --locations ./location_history.json \
  --documents ./Documents \
  --output ./my_wrapped_2024
```

### Development Workflow
1. Make changes to relevant parser/analyzer
2. Run tests: `pipenv run python tests/test_document_analyzer.py`
3. Run code quality checks: `pipenv run flake8 . && pipenv run black . && pipenv run mypy . --config-file=mypy.ini`
4. Test with sample data: `pipenv run python main.py --config sources/demo_config.yaml`

## Privacy & Security Notes
- **100% local processing** - no data leaves your device
- No network requests or external API calls
- Temporary files only, deleted after analysis
- All personal data analysis happens offline
- Consider data sensitivity when adding new features

## Architecture Notes

### Main Application Flow
1. CLI argument parsing in [main.py](main.py)
2. Data source identification and parsing
3. Analysis pipeline execution
4. Pattern and trend detection
5. HTML report generation

### Key Classes
- `DigitalLifeWrapped`: Main orchestrator class
- Various parsers for different data formats
- Specialized analyzers for each data type
- Report generator for HTML output

### Configuration System
- Constants in `src/config/analyzer_config.py`:
  - Productivity scoring weights and thresholds
  - Pattern matching configurations
  - Progress indicator patterns
  - Vocabulary analysis thresholds
- Environment-specific fallbacks for missing config
- Debug logging available via Python logging module

## Useful Files to Know
- [main.py](main.py): Application entry point and CLI
- [README.md](README.md): Comprehensive user documentation
- [TODO.md](TODO.md): Current development priorities
- [Pipfile](Pipfile): Python dependencies
- [.flake8](.flake8): Linting configuration

## Performance Considerations
- Processes 10,000+ photos in ~2 minutes
- Analyzes 50,000+ messages in ~30 seconds
- Memory efficient with streaming processing
- Progress indicators for large datasets

---
This project emphasizes privacy-first design and beautiful data storytelling, similar to Spotify Wrapped but for your entire digital life.