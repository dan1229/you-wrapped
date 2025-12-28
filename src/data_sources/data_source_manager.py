"""
Data Source Manager for Digital Life Wrapped

Manages multiple data sources and their configurations,
supporting both YAML configuration files and programmatic setup.
"""

import os
import yaml
from typing import Dict, List, Optional, Union


class DataSourceConfig:
    """Configuration for a single data source."""

    def __init__(
        self,
        source_type: str,
        name: str,
        config: Dict[str, Union[str, bool, List[str]]],
    ):
        self.source_type = source_type
        self.name = name
        self.config = config
        self.enabled = config.get("enabled", True)

    def __repr__(self):
        return f"DataSourceConfig(type={self.source_type}, name={self.name})"


class DataSourceManager:
    """Manages multiple data sources for Digital Life Wrapped."""

    def __init__(self, config_path: Optional[str] = None):
        self.data_sources: List[DataSourceConfig] = []
        self.config_path = config_path

        if config_path and os.path.exists(config_path):
            self.load_from_yaml(config_path)

    def load_from_yaml(self, config_path: str) -> None:
        """Load data source configurations from a YAML file."""
        try:
            with open(config_path, "r") as f:
                config_data = yaml.safe_load(f)

            self.data_sources = []

            # Load data sources from config
            for source_name, source_config in config_data.get(
                "data_sources", {}
            ).items():
                source_type = source_config.get("type")
                if not source_type:
                    print(f"Warning: No type specified for data source '{source_name}'")
                    continue

                data_source = DataSourceConfig(
                    source_type=source_type, name=source_name, config=source_config
                )
                self.data_sources.append(data_source)

            print(f"Loaded {len(self.data_sources)} data sources from {config_path}")

        except Exception as e:
            print(f"Error loading config from {config_path}: {str(e)}")

    def save_to_yaml(self, config_path: str) -> None:
        """Save current data source configurations to a YAML file."""
        try:
            config_data = {
                "# Digital Life Wrapped - Data Sources Configuration": None,
                "# This file defines all your data sources for analysis": None,
                "# You can enable/disable sources and configure paths here": None,
                "": None,
                "data_sources": {},
            }

            for source in self.data_sources:
                config_data["data_sources"][source.name] = {
                    "type": source.source_type,
                    **source.config,
                }

            with open(config_path, "w") as f:
                yaml.dump(config_data, f, default_flow_style=False, sort_keys=False)

            print(f"Saved data source configuration to {config_path}")

        except Exception as e:
            print(f"Error saving config to {config_path}: {str(e)}")

    def add_data_source(
        self,
        source_type: str,
        name: str,
        config: Dict[str, Union[str, bool, List[str]]],
    ) -> None:
        """Add a new data source configuration."""
        data_source = DataSourceConfig(
            source_type=source_type, name=name, config=config
        )
        self.data_sources.append(data_source)

    def remove_data_source(self, name: str) -> bool:
        """Remove a data source by name. Returns True if found and removed."""
        for i, source in enumerate(self.data_sources):
            if source.name == name:
                del self.data_sources[i]
                return True
        return False

    def get_data_source(self, name: str) -> Optional[DataSourceConfig]:
        """Get a data source configuration by name."""
        for source in self.data_sources:
            if source.name == name:
                return source
        return None

    def get_enabled_sources(self) -> List[DataSourceConfig]:
        """Get all enabled data sources."""
        return [source for source in self.data_sources if source.enabled]

    def get_sources_by_type(self, source_type: str) -> List[DataSourceConfig]:
        """Get all data sources of a specific type."""
        return [
            source for source in self.data_sources if source.source_type == source_type
        ]

    def validate_sources(self, enabled_only: bool = False) -> Dict[str, List[str]]:
        """Validate data sources and return any errors."""
        errors = {}

        sources_to_check = (
            self.get_enabled_sources() if enabled_only else self.data_sources
        )

        for source in sources_to_check:
            source_errors = []

            # Basic validation
            if not source.source_type:
                source_errors.append("Missing source type")

            # File/directory validation for local sources
            if source.source_type in ["file", "directory", "photos", "documents"]:
                path = source.config.get("path")
                if not path:
                    source_errors.append("Missing path configuration")
                elif not os.path.exists(path):
                    source_errors.append(f"Path does not exist: {path}")
                elif source.source_type == "directory" and not os.path.isdir(path):
                    source_errors.append(f"Path is not a directory: {path}")
                elif source.source_type == "file" and not os.path.isfile(path):
                    source_errors.append(f"Path is not a file: {path}")

            if source_errors:
                errors[source.name] = source_errors

        return errors

    def get_legacy_data_sources_dict(self) -> Dict[str, str]:
        """Convert to the legacy format expected by DigitalLifeWrapped.process_data_sources."""
        legacy_dict = {}

        for source in self.get_enabled_sources():
            # Map source types to legacy keys
            if source.source_type in ["photos", "photo", "images"]:
                legacy_dict["photos"] = source.config.get("path")
            elif source.source_type in ["messages", "message", "texts"]:
                legacy_dict["messages"] = source.config.get("path")
            elif source.source_type in ["locations", "location", "gps"]:
                legacy_dict["locations"] = source.config.get("path")
            elif source.source_type in ["documents", "document", "docs"]:
                legacy_dict["documents"] = source.config.get("path")
            elif source.source_type in ["notes", "journal", "text_files"]:
                # Map notes/journal to documents for now
                legacy_dict["documents"] = source.config.get("path")

        return legacy_dict

    def create_example_config(
        self,
    ) -> Dict[str, Dict[str, Dict[str, Union[str, bool, List[str]]]]]:
        """Create an example configuration structure."""
        return {
            "# Digital Life Wrapped - Data Sources Configuration": None,
            "# This file defines all your data sources for analysis": None,
            "": None,
            "data_sources": {
                "my_photos": {
                    "type": "photos",
                    "path": "~/Photos",
                    "description": "Main photo library",
                    "enabled": True,
                },
                "whatsapp_messages": {
                    "type": "messages",
                    "path": "~/Downloads/whatsapp_export.txt",
                    "description": "WhatsApp chat export",
                    "enabled": True,
                },
                "location_history": {
                    "type": "locations",
                    "path": "~/Downloads/location_history.json",
                    "description": "Google Takeout location data",
                    "enabled": True,
                },
                "my_documents": {
                    "type": "documents",
                    "path": "~/Documents",
                    "description": "Personal documents and writing",
                    "enabled": True,
                },
                "journal_notes": {
                    "type": "notes",
                    "path": "~/Notes/Journal",
                    "description": "Daily journal and notes",
                    "enabled": True,
                    "file_extensions": [".md", ".txt"],
                },
                "work_documents": {
                    "type": "documents",
                    "path": "~/Work/Documents",
                    "description": "Work-related documents",
                    "enabled": False,  # Disabled by default
                },
            },
        }

    def print_summary(self) -> None:
        """Print a summary of all configured data sources."""
        print("📊 Data Sources Configuration")
        print("=" * 50)

        if not self.data_sources:
            print("No data sources configured.")
            return

        enabled_count = len(self.get_enabled_sources())
        total_count = len(self.data_sources)

        print(f"Total: {total_count} | Enabled: {enabled_count}")
        print()

        for source in self.data_sources:
            status = "✅" if source.enabled else "❌"
            path = source.config.get("path", "No path configured")
            description = source.config.get("description", "")

            print(f"{status} {source.name} ({source.source_type})")
            print(f"   Path: {path}")
            if description:
                print(f"   Description: {description}")
            print()
