"""
File and Directory Data Sources for Digital Life Wrapped

Handles local file and directory data sources, which serve as the foundation
for most data collection and can simulate other integrations.
"""

import os
from typing import Dict, List, Union
from pathlib import Path


class FileDataSource:
    """Handles file-based data sources."""

    def __init__(
        self,
        path: str,
        source_type: str,
        config: Dict[str, Union[str, bool, int, List[str]]],
    ):
        self.path = Path(path).expanduser().resolve()
        self.source_type = source_type
        self.config = config

    def validate(self) -> List[str]:
        """Validate the data source configuration."""
        errors = []

        if not self.path.exists():
            errors.append(f"Path does not exist: {self.path}")
            return errors

        if self.source_type in ["photos", "documents"] and not self.path.is_dir():
            errors.append(
                f"Path must be a directory for {self.source_type}: {self.path}"
            )
        elif self.source_type in ["messages", "locations"] and not self.path.is_file():
            errors.append(f"Path must be a file for {self.source_type}: {self.path}")

        return errors

    def get_files(self) -> List[str]:
        """Get all relevant files from this data source."""
        if not self.path.exists():
            return []

        if self.path.is_file():
            return [str(self.path)]

        if self.path.is_dir():
            return self._get_files_from_directory()

        return []

    def _get_files_from_directory(self) -> List[str]:
        """Get files from directory based on source type and configuration."""
        files = []

        # Get file extensions to look for
        extensions = self._get_target_extensions()

        # Use recursive search if specified
        recursive = self.config.get("recursive", True)

        if recursive:
            pattern = "**/*"
        else:
            pattern = "*"

        for file_path in self.path.glob(pattern):
            if file_path.is_file():
                if not extensions or file_path.suffix.lower() in extensions:
                    files.append(str(file_path))

        return files

    def _get_target_extensions(self) -> set:
        """Get the file extensions to look for based on source type and config."""
        # Check if extensions are explicitly configured
        if "file_extensions" in self.config:
            return set(ext.lower() for ext in self.config["file_extensions"])

        # Default extensions by source type
        defaults = {
            "photos": {
                ".jpg",
                ".jpeg",
                ".png",
                ".tiff",
                ".tif",
                ".heic",
                ".webp",
                ".gif",
            },
            "documents": {".pdf", ".docx", ".doc", ".txt", ".md", ".rtf"},
            "notes": {".md", ".txt", ".org", ".rst"},
            "messages": {".json", ".csv", ".txt", ".xml"},
            "locations": {".json", ".csv", ".kml", ".gpx", ".xml"},
        }

        return defaults.get(self.source_type, set())

    def get_metadata(self) -> Dict[str, Union[str, bool, int, List[str]]]:
        """Get metadata about this data source."""
        if not self.path.exists():
            return {"exists": False, "error": f"Path does not exist: {self.path}"}

        metadata = {
            "exists": True,
            "path": str(self.path),
            "absolute_path": str(self.path.absolute()),
            "source_type": self.source_type,
            "is_file": self.path.is_file(),
            "is_directory": self.path.is_dir(),
        }

        if self.path.is_file():
            stat = self.path.stat()
            metadata.update(
                {
                    "file_size": stat.st_size,
                    "modified_time": stat.st_mtime,
                    "extension": self.path.suffix.lower(),
                }
            )
        elif self.path.is_dir():
            files = self.get_files()
            metadata.update(
                {
                    "total_files": len(files),
                    "target_extensions": list(self._get_target_extensions()),
                }
            )

        return metadata


class DirectoryDataSource(FileDataSource):
    """Specialized handler for directory-based data sources."""

    def __init__(
        self,
        path: str,
        source_type: str,
        config: Dict[str, Union[str, bool, int, List[str]]],
    ):
        super().__init__(path, source_type, config)

    def validate(self) -> List[str]:
        """Validate directory-specific requirements."""
        errors = []

        if not self.path.exists():
            errors.append(f"Directory does not exist: {self.path}")
        elif not self.path.is_dir():
            errors.append(f"Path is not a directory: {self.path}")
        elif not os.access(self.path, os.R_OK):
            errors.append(f"Directory is not readable: {self.path}")

        return errors

    def scan_structure(self) -> Dict[str, Union[str, bool, int, List[str]]]:
        """Scan and return the directory structure."""
        if not self.path.exists() or not self.path.is_dir():
            return {}

        structure = {
            "total_files": 0,
            "total_directories": 0,
            "file_types": {},
            "size_bytes": 0,
            "depth": 0,
        }

        try:
            for root, dirs, files in os.walk(self.path):
                current_depth = len(Path(root).relative_to(self.path).parts)
                structure["depth"] = max(structure["depth"], current_depth)
                structure["total_directories"] += len(dirs)

                for file in files:
                    file_path = Path(root) / file
                    if file_path.exists():
                        structure["total_files"] += 1

                        # Track file extensions
                        ext = file_path.suffix.lower()
                        structure["file_types"][ext] = (
                            structure["file_types"].get(ext, 0) + 1
                        )

                        # Track total size
                        try:
                            structure["size_bytes"] += file_path.stat().st_size
                        except (OSError, PermissionError):
                            pass

        except (OSError, PermissionError) as e:
            structure["scan_error"] = str(e)

        return structure


def create_data_source(
    source_type: str, path: str, config: Dict[str, Union[str, bool, int, List[str]]]
) -> FileDataSource:
    """Factory function to create appropriate data source objects."""

    # Expand user paths
    expanded_path = Path(path).expanduser()

    # For directory-based sources, use DirectoryDataSource
    if source_type in ["photos", "documents", "notes"] or expanded_path.is_dir():
        return DirectoryDataSource(str(expanded_path), source_type, config)
    else:
        return FileDataSource(str(expanded_path), source_type, config)


def validate_path(path: str) -> Dict[str, Union[str, bool, int, List[str]]]:
    """Validate a path and return detailed information."""
    expanded_path = Path(path).expanduser().resolve()

    result = {
        "original_path": path,
        "expanded_path": str(expanded_path),
        "exists": expanded_path.exists(),
        "is_file": False,
        "is_directory": False,
        "readable": False,
        "errors": [],
    }

    if not expanded_path.exists():
        result["errors"].append(f"Path does not exist: {expanded_path}")
        return result

    result["is_file"] = expanded_path.is_file()
    result["is_directory"] = expanded_path.is_dir()
    result["readable"] = os.access(expanded_path, os.R_OK)

    if not result["readable"]:
        result["errors"].append(f"Path is not readable: {expanded_path}")

    return result
