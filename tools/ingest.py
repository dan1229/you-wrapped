#!/usr/bin/env python3
"""
Enhanced Data Ingestion CLI for Digital Life Wrapped

A command-line interface for the new context-efficient data ingestion system.
This tool focuses on creating optimized data structures for LLM context usage.
"""

import argparse
import sys
import os
import logging
from typing import Optional

# Set up project imports early to enable src imports
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.data_sources.context_ingestion import (  # noqa: E402
    ContextEfficientIngestion,
    create_context_efficient_ingestion,
)
from src.data_sources.context_formatter import (  # noqa: E402
    ContextOutputManager,
    get_llm_context,
)
from src.data_sources.data_source_manager import DataSourceManager  # noqa: E402

PROJECT_ROOT = project_root


def setup_logging(verbose: bool = False) -> None:
    """Set up logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def create_sample_config(config_path: str) -> None:
    """Create a sample configuration file."""
    manager = DataSourceManager()
    example_config = manager.create_example_config()

    import yaml

    with open(config_path, "w") as f:
        yaml.dump(example_config, f, default_flow_style=False, sort_keys=False)

    print(f"✅ Created sample configuration at: {config_path}")
    print("\n📝 Next steps:")
    print(f"1. Edit {config_path} to point to your actual data")
    print(f"2. Run: python ingest.py --config {config_path}")
    print(
        "3. Or test with a single directory: python ingest.py --directory /path/to/data"
    )


def ingest_from_config(
    config_path: str,
    output_dir: Optional[str] = None,
    focus_type: Optional[str] = None,
    verbose: bool = False,
) -> None:
    """Ingest data using a configuration file."""

    if not os.path.exists(config_path):
        print(f"❌ Configuration file not found: {config_path}")
        print(
            f"💡 Create a sample config with: python ingest.py --create-config {config_path}"
        )
        return

    print(f"📋 Loading configuration from: {config_path}")

    # Create ingestion system
    try:
        ingestion = create_context_efficient_ingestion(config_path)
    except Exception as e:
        print(f"❌ Error loading configuration: {e}")
        return

    # Check what sources are available
    enabled_sources = ingestion.data_source_manager.get_enabled_sources()
    if not enabled_sources:
        print("❌ No enabled data sources found in configuration.")
        print("💡 Edit your config file to enable at least one data source.")
        return

    print(f"🎯 Found {len(enabled_sources)} enabled data sources:")
    for source in enabled_sources:
        print(
            f"   • {source.name} ({source.source_type}): {source.config.get('path', 'No path')}"
        )

    # Validate sources (only enabled ones)
    print("\n🔍 Validating enabled data sources...")
    validation_errors = ingestion.data_source_manager.validate_sources(
        enabled_only=True
    )
    if validation_errors:
        print("⚠️  Validation issues found in enabled sources:")
        for source_name, errors in validation_errors.items():
            print(f"   • {source_name}: {', '.join(errors)}")

        if verbose:
            response = input("\n❓ Continue anyway? (y/N): ").strip().lower()
            if response != "y":
                print("❌ Ingestion cancelled.")
                return
        else:
            print("❌ Please fix validation errors before continuing.")
            return
    else:
        print("✅ All enabled sources validated successfully.")

    # Perform ingestion
    print("\n🚀 Starting enhanced data ingestion...")
    try:
        results = ingestion.ingest_all_sources()
    except Exception as e:
        print(f"❌ Error during ingestion: {e}")
        if verbose:
            import traceback

            traceback.print_exc()
        return

    # Determine output directory
    if not output_dir:
        timestamp = results["ingestion_timestamp"].replace(":", "-").split(".")[0]
        output_dir = os.path.join(PROJECT_ROOT, f"output/config_ingest_{timestamp}")

    # Save results in all formats
    print(f"\n💾 Saving results to: {output_dir}")
    output_manager = ContextOutputManager()
    saved_files = output_manager.save_all_formats(results, output_dir)

    # Show summary
    print("\n🎉 Ingestion complete!")
    print(f"📊 {results['context_summary']}")
    print("\n📂 Output files:")
    for format_name, file_path in saved_files.items():
        print(f"   • {format_name}: {file_path}")

    # Show focused context if requested
    if focus_type:
        print(f"\n🎯 Focused context for '{focus_type}':")
        print("=" * 60)
        focused_context = output_manager.get_optimized_context(results, focus_type)
        print(focused_context)
        print("=" * 60)

    # Show LLM context preview
    print("\n🤖 LLM Context Preview (first 500 chars):")
    print("-" * 60)
    llm_context = get_llm_context(results)
    print(llm_context[:500] + "..." if len(llm_context) > 500 else llm_context)
    print("-" * 60)


def ingest_directory(
    directory_path: str,
    source_type: Optional[str] = None,
    output_dir: Optional[str] = None,
    verbose: bool = False,
) -> None:
    """Quick ingestion of a single directory."""

    if not os.path.exists(directory_path):
        print(f"❌ Directory not found: {directory_path}")
        return

    if not os.path.isdir(directory_path):
        print(f"❌ Path is not a directory: {directory_path}")
        return

    print(f"📂 Ingesting directory: {directory_path}")

    # Auto-detect source type if not provided
    if not source_type:
        source_type = "documents"  # Default

        # Simple auto-detection based on directory name
        dir_name = os.path.basename(directory_path).lower()
        if any(keyword in dir_name for keyword in ["photo", "image", "picture", "pic"]):
            source_type = "photos"
        elif any(keyword in dir_name for keyword in ["note", "journal", "writing"]):
            source_type = "documents"

        print(f"🔍 Auto-detected source type: {source_type}")

    # Create temporary configuration
    manager = DataSourceManager()
    manager.add_data_source(
        source_type,
        "temp_source",
        {
            "path": directory_path,
            "description": f"Quick ingestion of {directory_path}",
            "enabled": True,
        },
    )

    # Create ingestion system
    ingestion = ContextEfficientIngestion(manager)

    # Perform ingestion
    print("🚀 Starting ingestion...")
    try:
        results = ingestion.ingest_all_sources()
    except Exception as e:
        print(f"❌ Error during ingestion: {e}")
        if verbose:
            import traceback

            traceback.print_exc()
        return

    # Determine output directory
    if not output_dir:
        timestamp = results["ingestion_timestamp"].replace(":", "-").split(".")[0]
        output_dir = os.path.join(PROJECT_ROOT, f"output/quick_ingest_{timestamp}")

    # Save results
    print(f"\n💾 Saving results to: {output_dir}")
    output_manager = ContextOutputManager()
    output_manager.save_all_formats(results, output_dir)

    # Show summary
    print("\n🎉 Quick ingestion complete!")
    print(f"📊 {results['context_summary']}")

    # Show optimized context
    print("\n🤖 Optimized LLM Context:")
    print("=" * 80)
    context = get_llm_context(results, source_type)
    print(context)
    print("=" * 80)

    print(f"\n📂 Full results saved to: {output_dir}")


def list_sources(config_path: str) -> None:
    """List all sources in a configuration file."""

    if not os.path.exists(config_path):
        print(f"❌ Configuration file not found: {config_path}")
        return

    try:
        manager = DataSourceManager(config_path)
        manager.print_summary()
    except Exception as e:
        print(f"❌ Error loading configuration: {e}")


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="Enhanced Data Ingestion for Digital Life Wrapped",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create a sample configuration file
  python tools/ingest.py --create-config sources/my_data.yaml

  # Ingest using configuration file
  python tools/ingest.py --config sources/my_data.yaml

  # Quick ingest of a directory
  python tools/ingest.py --directory ~/Documents

  # Focus on specific data type
  python tools/ingest.py --config sources/my_data.yaml --focus documents

  # List configured sources
  python tools/ingest.py --list-sources sources/my_data.yaml

The enhanced ingestion system creates:
  - Context-optimized summaries for LLM usage
  - Structured JSON data for programmatic access
  - Markdown reports for human reading
  - CSV exports for analysis in spreadsheets
        """,
    )

    # Main operation modes
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--config", help="Configuration file with data sources")
    group.add_argument("--directory", help="Quick ingest a single directory")
    group.add_argument("--create-config", help="Create a sample configuration file")
    group.add_argument("--list-sources", help="List sources in configuration file")

    # Additional options
    parser.add_argument("--output", "-o", help="Output directory for results")
    parser.add_argument(
        "--source-type",
        choices=["documents", "photos", "messages", "locations"],
        help="Source type for directory ingestion",
    )
    parser.add_argument(
        "--focus",
        choices=["documents", "photos", "messages", "locations"],
        help="Focus output on specific source type",
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.verbose)

    try:
        if args.create_config:
            create_sample_config(args.create_config)

        elif args.list_sources:
            list_sources(args.list_sources)

        elif args.directory:
            ingest_directory(
                args.directory, args.source_type, args.output, args.verbose
            )

        elif args.config:
            ingest_from_config(args.config, args.output, args.focus, args.verbose)

    except KeyboardInterrupt:
        print("\n\n⏹️  Operation cancelled by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        if args.verbose:
            import traceback

            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
