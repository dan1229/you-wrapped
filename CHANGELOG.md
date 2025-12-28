# Changelog

#### By: [Daniel Nazarian](https://www.danielnazarian.com) 🐧👹
##### Contact me at <dnaz@danielnazarian.com>

-------------------------------------------------------

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).


-------------------------------------------------------

## [Released]

-------------------------------------------------------

### [1.0.0] - 2025-12-28
- MVP Release!!!
- **Smart Content Analysis Engine**: Intelligent content categorization and specialized analyzers
    - **Automated Content Detection**: Pattern-based categorization for workouts, journal entries, todos, projects, recurring tasks
    - **Six Specialized Analyzers**: Domain-specific insights for workout patterns, journal sentiment, task productivity, project tracking, and daily activity rhythms
    - **Cross-Analyzer Data Pipeline**: Standardized data format with type-safe dataclasses and centralized data sharing
    - **Configuration System**: YAML-based analyzer configuration with runtime updates and configurable thresholds
- **Enhanced Data Source Management**: YAML-based configuration with intelligent ingestion
    - **Configuration System**: `data_sources.yaml` support with template generation and multi-source type handling
    - **Context-Efficient Ingestion**: Smart content summarization with LLM-optimized output and multiple export formats
    - **Enhanced CLI**: New commands for config management (`--create-config`, `--config`, `--list-sources`, `--enhanced-ingest`)
    - **Specialized Tools**: Dedicated `tools/` directory with standalone `ingest.py` utility
- **Advanced Document Analysis & Insights**: Deep content analysis with work progress and emotional journey tracking
    - **Work Progress Tracking**: Productivity scoring, task completion rates, and project progress indicators with TODO/DOING/DONE detection
    - **Emotional Journey Analysis**: Content sentiment themes, life area categorization, and emotional distribution visualization
    - **Enhanced Report Generation**: New dedicated sections for work progress and emotional insights with detailed charts and metrics
    - **Data Source Attribution**: Clear source indicators on all statistics for transparency and data accuracy verification
    - **Visual Improvements**: Centered footer formatting and refined HTML report styling
- **Web UI & Logging**: Flask-based dashboard with comprehensive logging
    - **Web Dashboard**: Edit YAML configs, run analyses, and view reports through browser interface
    - **Security Improvements**: Environment-based configuration, input validation, subprocess timeout handling
    - **Comprehensive Logging**: All analysis runs (CLI and web) automatically save console output to `analysis.log`
    - **Enhanced Output Display**: Config names in filenames, formatted timestamps, toast notifications
    - **VS Code Integration**: Launch configurations for debugging and development
- Updated docs + code to make it public ready!

-------------------------------------------------------

##### Copyright © [Daniel Nazarian](https://danielnazarian.com)
