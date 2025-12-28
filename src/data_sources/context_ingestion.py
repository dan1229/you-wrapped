"""
Context-Efficient Data Ingestion for Digital Life Wrapped

This module provides enhanced data ingestion capabilities that focus on creating
structured, summarized data optimized for LLM context usage while maintaining
the rich insights needed for analysis.
"""

import os
import json
from typing import Dict, List, Optional, Union, TypedDict, Any
from datetime import datetime
from pathlib import Path
from collections import defaultdict, Counter
import logging

from .data_source_manager import DataSourceManager, DataSourceConfig
from .file_data_source import FileDataSource, create_data_source


class TextSummary(TypedDict, total=False):
    summary: str
    word_count: int
    char_count: int
    truncated: bool
    original_word_count: Optional[int]
    original_char_count: Optional[int]
    summary_word_count: Optional[int]
    summary_char_count: Optional[int]
    compression_ratio: Optional[float]


class FileInfo(TypedDict):
    path: str
    size: int
    modified: str
    content: Optional[str]
    summary: Optional[TextSummary]


class ThemeInfo(TypedDict):
    theme: str
    frequency: int
    relative_frequency: float


class IngestionResult(TypedDict):
    files: List[FileInfo]
    summary: Dict[str, Union[str, int]]
    metadata: Dict[str, Union[str, int, List[str]]]


class ContentSummarizer:
    """Summarizes content to make it context-efficient."""

    def __init__(self):
        self.max_content_length = 2000  # Max chars per content block
        self.max_items_per_category = 50  # Max items to keep per category

    def summarize_text_content(
        self, content: str, content_type: str = "text"
    ) -> TextSummary:
        """Summarize text content for efficient context usage."""
        if not content or len(content.strip()) == 0:
            return {"summary": "", "word_count": 0, "char_count": 0, "truncated": False}

        # Basic statistics
        word_count = len(content.split())
        char_count = len(content)

        # If content is short enough, keep it as-is
        if char_count <= self.max_content_length:
            return {
                "summary": content,
                "word_count": word_count,
                "char_count": char_count,
                "truncated": False,
            }

        # Create an intelligent summary
        sentences = content.split(".")
        summary_parts = []
        current_length = 0

        # Take first few sentences and last few sentences
        for i, sentence in enumerate(sentences[:3]):  # First 3 sentences
            if current_length + len(sentence) < self.max_content_length * 0.7:
                summary_parts.append(sentence.strip())
                current_length += len(sentence)

        if len(sentences) > 6:
            summary_parts.append("...")
            # Add last 2 sentences
            for sentence in sentences[-2:]:
                if current_length + len(sentence) < self.max_content_length:
                    summary_parts.append(sentence.strip())
                    current_length += len(sentence)

        summary = ". ".join(summary_parts)

        return {
            "summary": summary,
            "original_word_count": word_count,
            "original_char_count": char_count,
            "summary_word_count": len(summary.split()),
            "summary_char_count": len(summary),
            "truncated": True,
            "compression_ratio": len(summary) / char_count if char_count > 0 else 0,
        }

    def extract_key_themes(
        self, texts: List[str], max_themes: int = 10
    ) -> List[ThemeInfo]:
        """Extract key themes from a collection of texts."""
        if not texts:
            return []

        # Simple keyword extraction based on frequency
        word_counts = Counter()

        for text in texts:
            words = text.lower().split()
            # Filter out common words and short words
            meaningful_words = [
                word.strip('.,!?()[]{}":;-')
                for word in words
                if len(word.strip('.,!?()[]{}":;-')) > 3
                and word.strip('.,!?()[]{}":;-')
                not in {
                    "the",
                    "and",
                    "that",
                    "have",
                    "for",
                    "not",
                    "with",
                    "you",
                    "this",
                    "but",
                    "his",
                    "from",
                    "they",
                    "she",
                    "her",
                    "been",
                    "than",
                    "its",
                    "who",
                    "did",
                    "get",
                    "has",
                    "had",
                    "him",
                    "what",
                    "said",
                    "all",
                    "were",
                    "when",
                    "would",
                    "there",
                    "each",
                    "which",
                    "their",
                    "time",
                    "will",
                }
            ]
            word_counts.update(meaningful_words)

        # Get top themes
        themes = []
        for word, count in word_counts.most_common(max_themes):
            themes.append(
                {
                    "theme": word,
                    "frequency": count,
                    "relative_frequency": count / len(texts) if texts else 0,
                }
            )

        return themes


class ContextOptimizedStructure:
    """Creates optimized data structures for LLM context usage."""

    def __init__(self):
        self.summarizer = ContentSummarizer()

    def structure_temporal_data(
        self, items: List[Dict[str, Any]], date_field: str = "timestamp"
    ) -> Dict[str, Any]:
        """Structure data with temporal awareness for efficient querying."""
        if not items:
            return {"summary": "No data available", "temporal_structure": {}}

        # Group by time periods
        temporal_groups = {
            "by_year": defaultdict(list),
            "by_month": defaultdict(list),
            "by_day_of_week": defaultdict(list),
            "by_hour": defaultdict(list),
        }

        date_range = {"earliest": None, "latest": None}

        for item in items:
            timestamp = item.get(date_field)
            if not timestamp:
                continue

            try:
                # Parse timestamp
                if isinstance(timestamp, str):
                    dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                elif isinstance(timestamp, datetime):
                    dt = timestamp
                else:
                    continue

                # Update date range
                if not date_range["earliest"] or dt < date_range["earliest"]:
                    date_range["earliest"] = dt
                if not date_range["latest"] or dt > date_range["latest"]:
                    date_range["latest"] = dt

                # Group by different time periods
                temporal_groups["by_year"][dt.year].append(item)
                temporal_groups["by_month"][f"{dt.year}-{dt.month:02d}"].append(item)
                temporal_groups["by_day_of_week"][dt.strftime("%A")].append(item)
                temporal_groups["by_hour"][dt.hour].append(item)

            except Exception:
                continue

        # Create summary statistics
        total_items = len(items)
        time_span_days = 0
        if date_range["earliest"] and date_range["latest"]:
            time_span_days = (date_range["latest"] - date_range["earliest"]).days

        # Generate insights
        insights = {
            "total_items": total_items,
            "date_range": {
                "earliest": (
                    date_range["earliest"].isoformat()
                    if date_range["earliest"]
                    else None
                ),
                "latest": (
                    date_range["latest"].isoformat() if date_range["latest"] else None
                ),
                "span_days": time_span_days,
            },
            "temporal_patterns": {
                "most_active_year": (
                    max(temporal_groups["by_year"].items(), key=lambda x: len(x[1]))[0]
                    if temporal_groups["by_year"]
                    else None
                ),
                "most_active_month": (
                    max(temporal_groups["by_month"].items(), key=lambda x: len(x[1]))[0]
                    if temporal_groups["by_month"]
                    else None
                ),
                "most_active_day": (
                    max(
                        temporal_groups["by_day_of_week"].items(),
                        key=lambda x: len(x[1]),
                    )[0]
                    if temporal_groups["by_day_of_week"]
                    else None
                ),
                "most_active_hour": (
                    max(temporal_groups["by_hour"].items(), key=lambda x: len(x[1]))[0]
                    if temporal_groups["by_hour"]
                    else None
                ),
            },
            "distribution": {
                "by_year": {
                    year: len(items)
                    for year, items in temporal_groups["by_year"].items()
                },
                "by_day_of_week": {
                    day: len(items)
                    for day, items in temporal_groups["by_day_of_week"].items()
                },
            },
        }

        return {
            "summary": f"Analyzed {total_items} items spanning {time_span_days} days",
            "temporal_structure": insights,
            "grouped_data": {k: dict(v) for k, v in temporal_groups.items()},
        }

    def create_content_hierarchy(
        self, items: List[Dict[str, Any]], content_field: str = "content"
    ) -> Dict[str, Any]:
        """Create a hierarchical structure of content for efficient browsing."""
        if not items:
            return {"summary": "No content available", "hierarchy": {}}

        # Extract all content
        all_content = []
        for item in items:
            content = item.get(content_field, "")
            if content and isinstance(content, str):
                all_content.append(content)

        # Generate themes
        themes = self.summarizer.extract_key_themes(all_content)

        # Create content samples
        content_samples = []
        for i, content in enumerate(all_content[:10]):  # First 10 items
            summary = self.summarizer.summarize_text_content(content)
            content_samples.append(
                {
                    "index": i,
                    "summary": summary["summary"],
                    "word_count": summary.get(
                        "original_word_count", summary["word_count"]
                    ),
                    "truncated": summary.get("truncated", False),
                }
            )

        return {
            "summary": f"Processed {len(all_content)} content items",
            "hierarchy": {
                "key_themes": themes,
                "content_samples": content_samples,
                "total_items": len(items),
                "content_stats": {
                    "total_content_items": len(all_content),
                    "avg_content_length": (
                        sum(len(c) for c in all_content) / len(all_content)
                        if all_content
                        else 0
                    ),
                },
            },
        }


class ContextEfficientIngestion:
    """Main class for context-efficient data ingestion."""

    def __init__(self, data_source_manager: DataSourceManager):
        self.data_source_manager = data_source_manager
        self.summarizer = ContentSummarizer()
        self.structure_optimizer = ContextOptimizedStructure()
        self.logger = logging.getLogger(__name__)

    def ingest_all_sources(self) -> Dict[str, Any]:
        """Ingest all enabled data sources and create context-efficient structures."""
        results = {
            "ingestion_timestamp": datetime.now().isoformat(),
            "sources_processed": [],
            "structured_data": {},
            "global_insights": {},
            "context_summary": "",
        }

        enabled_sources = self.data_source_manager.get_enabled_sources()

        if not enabled_sources:
            self.logger.warning("No enabled data sources found")
            results["context_summary"] = "No data sources available for ingestion"
            return results

        # Process each source
        for source_config in enabled_sources:
            self.logger.info(f"Processing source: {source_config.name}")

            try:
                source_result = self.ingest_single_source(source_config)
                results["structured_data"][source_config.name] = source_result
                results["sources_processed"].append(
                    {
                        "name": source_config.name,
                        "type": source_config.source_type,
                        "status": "success",
                        "items_processed": source_result.get("total_items", 0),
                    }
                )
            except Exception as e:
                self.logger.error(f"Error processing source {source_config.name}: {e}")
                results["sources_processed"].append(
                    {
                        "name": source_config.name,
                        "type": source_config.source_type,
                        "status": "error",
                        "error": str(e),
                    }
                )

        # Generate global insights
        results["global_insights"] = self._generate_global_insights(
            results["structured_data"]
        )
        results["context_summary"] = self._generate_context_summary(results)

        return results

    def ingest_single_source(self, source_config: DataSourceConfig) -> Dict[str, Any]:
        """Ingest a single data source and create optimized structure."""
        data_source = create_data_source(
            source_config.source_type,
            source_config.config.get("path", ""),
            source_config.config,
        )

        # Validate the source
        validation_errors = data_source.validate()
        if validation_errors:
            raise ValueError(
                f"Source validation failed: {', '.join(validation_errors)}"
            )

        # Get source metadata
        metadata = data_source.get_metadata()

        # Process based on source type
        if source_config.source_type in ["photos", "photo", "images"]:
            return self._ingest_photo_source(data_source, metadata)
        elif source_config.source_type in ["messages", "message", "texts"]:
            return self._ingest_message_source(data_source, metadata)
        elif source_config.source_type in ["documents", "document", "docs", "notes"]:
            return self._ingest_document_source(data_source, metadata)
        elif source_config.source_type in ["locations", "location", "gps"]:
            return self._ingest_location_source(data_source, metadata)
        else:
            return self._ingest_generic_source(data_source, metadata)

    def _ingest_photo_source(
        self, data_source: FileDataSource, metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Ingest photo data with context optimization."""
        files = data_source.get_files()

        # Create efficient photo metadata structure
        photo_data = []
        for file_path in files[:100]:  # Limit for context efficiency
            try:
                stat = os.stat(file_path)
                photo_info = {
                    "filename": os.path.basename(file_path),
                    "path": file_path,
                    "size_bytes": stat.st_size,
                    "timestamp": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "extension": Path(file_path).suffix.lower(),
                }
                photo_data.append(photo_info)
            except Exception as e:
                self.logger.warning(f"Could not process photo {file_path}: {e}")
                continue

        # Create temporal structure
        temporal_structure = self.structure_optimizer.structure_temporal_data(
            photo_data, "timestamp"
        )

        return {
            "source_type": "photos",
            "total_items": len(files),
            "processed_items": len(photo_data),
            "metadata": metadata,
            "temporal_analysis": temporal_structure,
            "file_type_distribution": self._get_file_type_distribution(files),
            "context_summary": f"Photo collection with {len(files)} images spanning {temporal_structure['temporal_structure']['date_range']['span_days']} days",
        }

    def _ingest_document_source(
        self, data_source: FileDataSource, metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Ingest document data with intelligent content summarization."""
        files = data_source.get_files()

        document_data = []
        all_content = []

        for file_path in files[:50]:  # Limit for context efficiency
            try:
                content = self._extract_text_content(file_path)
                if content:
                    stat = os.stat(file_path)
                    summary = self.summarizer.summarize_text_content(content)

                    doc_info = {
                        "filename": os.path.basename(file_path),
                        "path": file_path,
                        "size_bytes": stat.st_size,
                        "timestamp": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "extension": Path(file_path).suffix.lower(),
                        "content_summary": summary,
                        "word_count": summary.get(
                            "original_word_count", summary["word_count"]
                        ),
                    }

                    document_data.append(doc_info)
                    all_content.append(content)

            except Exception as e:
                self.logger.warning(f"Could not process document {file_path}: {e}")
                continue

        # Create content hierarchy
        content_hierarchy = self.structure_optimizer.create_content_hierarchy(
            [{"content": content} for content in all_content]
        )

        # Create temporal structure
        temporal_structure = self.structure_optimizer.structure_temporal_data(
            document_data, "timestamp"
        )

        return {
            "source_type": "documents",
            "total_items": len(files),
            "processed_items": len(document_data),
            "metadata": metadata,
            "content_analysis": content_hierarchy,
            "temporal_analysis": temporal_structure,
            "file_type_distribution": self._get_file_type_distribution(files),
            "context_summary": f"Document collection with {len(document_data)} files, {content_hierarchy['hierarchy']['content_stats']['total_content_items']} content items",
        }

    def _ingest_message_source(
        self, data_source: FileDataSource, metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Ingest message data with conversation analysis."""
        files = data_source.get_files()

        if not files:
            return {
                "source_type": "messages",
                "total_items": 0,
                "error": "No message files found",
            }

        # For now, create a placeholder structure
        # In a real implementation, you'd parse the actual message format
        return {
            "source_type": "messages",
            "total_items": len(files),
            "metadata": metadata,
            "context_summary": f"Message data from {len(files)} files",
        }

    def _ingest_location_source(
        self, data_source: FileDataSource, metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Ingest location data with travel pattern analysis."""
        files = data_source.get_files()

        if not files:
            return {
                "source_type": "locations",
                "total_items": 0,
                "error": "No location files found",
            }

        return {
            "source_type": "locations",
            "total_items": len(files),
            "metadata": metadata,
            "context_summary": f"Location data from {len(files)} files",
        }

    def _ingest_generic_source(
        self, data_source: FileDataSource, metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generic ingestion for unknown source types."""
        files = data_source.get_files()

        return {
            "source_type": "generic",
            "total_items": len(files),
            "metadata": metadata,
            "context_summary": f"Generic data source with {len(files)} files",
        }

    def _extract_text_content(self, file_path: str) -> Optional[str]:
        """Extract text content from various file types."""
        try:
            extension = Path(file_path).suffix.lower()

            if extension in [".txt", ".md"]:
                with open(file_path, "r", encoding="utf-8") as f:
                    return f.read()
            elif extension == ".pdf":
                # For now, return placeholder - would integrate PyPDF2 in real implementation
                return f"PDF content from {os.path.basename(file_path)}"
            elif extension in [".docx", ".doc"]:
                # For now, return placeholder - would integrate python-docx in real implementation
                return f"Document content from {os.path.basename(file_path)}"
            else:
                # Try reading as plain text
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                    return content if len(content.strip()) > 0 else None

        except Exception as e:
            self.logger.warning(f"Could not extract content from {file_path}: {e}")
            return None

    def _get_file_type_distribution(self, files: List[str]) -> Dict[str, int]:
        """Get distribution of file types."""
        distribution = Counter()
        for file_path in files:
            extension = Path(file_path).suffix.lower()
            distribution[extension] += 1
        return dict(distribution)

    def _generate_global_insights(
        self, structured_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate insights across all data sources."""
        total_items = sum(
            source_data.get("total_items", 0)
            for source_data in structured_data.values()
        )

        source_types = [
            source_data.get("source_type", "unknown")
            for source_data in structured_data.values()
        ]

        return {
            "total_sources": len(structured_data),
            "total_items_across_sources": total_items,
            "source_type_distribution": dict(Counter(source_types)),
            "processing_timestamp": datetime.now().isoformat(),
        }

    def _generate_context_summary(self, results: Dict[str, Any]) -> str:
        """Generate a concise summary for context usage."""
        successful_sources = [
            s for s in results["sources_processed"] if s["status"] == "success"
        ]

        total_items = sum(s.get("items_processed", 0) for s in successful_sources)
        source_types = [s["type"] for s in successful_sources]

        summary = f"Processed {len(successful_sources)} data sources containing {total_items} total items. "
        summary += f"Source types: {', '.join(set(source_types))}. "

        if results["global_insights"]["total_sources"] > 0:
            summary += "Data spans multiple formats and provides comprehensive digital life insights."

        return summary


def create_context_efficient_ingestion(
    config_path: Optional[str] = None,
) -> ContextEfficientIngestion:
    """Factory function to create a context-efficient ingestion system."""
    data_source_manager = DataSourceManager(config_path)
    return ContextEfficientIngestion(data_source_manager)


# Example usage functions
def quick_ingest_directory(
    directory_path: str, output_path: Optional[str] = None
) -> Dict[str, Any]:
    """Quick ingestion of a directory with automatic source type detection."""
    from .data_source_manager import DataSourceManager

    # Create a temporary data source manager
    manager = DataSourceManager()

    # Add the directory as a generic source
    manager.add_data_source(
        "documents",
        "auto_detected",
        {
            "path": directory_path,
            "description": f"Auto-detected source from {directory_path}",
            "enabled": True,
        },
    )

    # Create ingestion system and process
    ingestion = ContextEfficientIngestion(manager)
    results = ingestion.ingest_all_sources()

    # Save results if output path provided
    if output_path:
        with open(output_path, "w") as f:
            json.dump(results, f, indent=2, default=str)

    return results


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)

    # Test with a directory
    test_dir = input("Enter a directory path to test ingestion: ").strip()
    if os.path.exists(test_dir):
        results = quick_ingest_directory(test_dir, "test_ingestion_results.json")
        print("Ingestion complete! Results saved to test_ingestion_results.json")
        print(f"Summary: {results['context_summary']}")
    else:
        print("Directory not found")
