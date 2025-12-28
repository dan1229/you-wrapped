"""
Standardized Data Format for Digital Life Wrapped
Provides consistent data structures for cross-analyzer compatibility
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, field
import pandas as pd


@dataclass
class StandardizedEntry:
    """
    Standardized data entry that all analyzers can work with.
    """

    id: str
    text: str
    timestamp: Optional[datetime] = None
    source_type: str = "unknown"  # notes, photos, messages, documents, etc.
    source_path: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    # Content classification
    content_type: Optional[str] = None  # workout, journal, todo, project, etc.
    confidence_score: float = 0.0

    # Derived fields (populated during analysis)
    word_count: Optional[int] = None
    char_count: Optional[int] = None
    sentiment_score: Optional[float] = None
    emotional_indicators: Dict[str, int] = field(default_factory=dict)

    def __post_init__(self):
        """Calculate derived fields after initialization."""
        if self.text:
            self.word_count = len(self.text.split())
            self.char_count = len(self.text)


@dataclass
class AnalysisResult:
    """
    Standardized analysis result format.
    """

    analyzer_name: str
    entry_id: str
    timestamp: datetime
    insights: Dict[str, Any]
    confidence: float
    tags: List[str] = field(default_factory=list)

    # Specific analysis types
    numerical_data: Dict[str, float] = field(
        default_factory=dict
    )  # For workout metrics, etc.
    categorical_data: Dict[str, str] = field(
        default_factory=dict
    )  # For classifications
    temporal_data: Dict[str, Any] = field(
        default_factory=dict
    )  # For time-based insights


class DataStandardizer:
    """
    Converts different data sources into standardized format for analysis.
    """

    def __init__(self):
        self.supported_sources = {
            "notes": self._standardize_notes,
            "photos": self._standardize_photos,
            "messages": self._standardize_messages,
            "documents": self._standardize_documents,
            "locations": self._standardize_locations,
        }

    def standardize_data(
        self, data: List[Dict[str, Any]], source_type: str
    ) -> List[StandardizedEntry]:
        """
        Convert raw data to standardized format.

        Args:
            data: List of raw data items
            source_type: Type of data source (notes, photos, messages, etc.)

        Returns:
            List of StandardizedEntry objects
        """
        if source_type not in self.supported_sources:
            raise ValueError(f"Unsupported source type: {source_type}")

        standardizer_func = self.supported_sources[source_type]
        return standardizer_func(data)

    def _standardize_notes(self, data: List[Dict[str, Any]]) -> List[StandardizedEntry]:
        """Standardize notes/text data."""
        entries = []

        for i, item in enumerate(data):
            entry = StandardizedEntry(
                id=item.get("id", f"note_{i}"),
                text=item.get("text", item.get("content", "")),
                timestamp=self._parse_timestamp(
                    item.get("timestamp", item.get("created_at"))
                ),
                source_type="notes",
                source_path=item.get("path", item.get("file_path")),
                metadata={
                    "filename": item.get("filename"),
                    "file_size": item.get("file_size"),
                    "modified_at": item.get("modified_at"),
                    "tags": item.get("tags", []),
                    "category": item.get("category"),
                },
            )
            entries.append(entry)

        return entries

    def _standardize_photos(
        self, data: List[Dict[str, Any]]
    ) -> List[StandardizedEntry]:
        """Standardize photo data."""
        entries = []

        for i, item in enumerate(data):
            # Extract text from photo metadata, descriptions, or OCR
            text_content = self._extract_photo_text(item)

            entry = StandardizedEntry(
                id=item.get("id", f"photo_{i}"),
                text=text_content,
                timestamp=self._parse_timestamp(
                    item.get("timestamp", item.get("date_taken"))
                ),
                source_type="photos",
                source_path=item.get("path"),
                metadata={
                    "filename": item.get("filename"),
                    "location": item.get("location"),
                    "camera": item.get("camera"),
                    "resolution": item.get("resolution"),
                    "file_size": item.get("file_size"),
                    "exif_data": item.get("exif_data", {}),
                    "faces_detected": item.get("faces_detected", 0),
                },
            )
            entries.append(entry)

        return entries

    def _standardize_messages(
        self, data: List[Dict[str, Any]]
    ) -> List[StandardizedEntry]:
        """Standardize message data."""
        entries = []

        for i, item in enumerate(data):
            entry = StandardizedEntry(
                id=item.get("id", f"message_{i}"),
                text=item.get("text", item.get("message", "")),
                timestamp=self._parse_timestamp(item.get("timestamp")),
                source_type="messages",
                source_path=item.get("source_file"),
                metadata={
                    "sender": item.get("sender", item.get("from")),
                    "recipient": item.get("recipient", item.get("to")),
                    "platform": item.get("platform", item.get("app")),
                    "chat_name": item.get("chat_name", item.get("conversation")),
                    "message_type": item.get("message_type", "text"),
                    "attachments": item.get("attachments", []),
                },
            )
            entries.append(entry)

        return entries

    def _standardize_documents(
        self, data: List[Dict[str, Any]]
    ) -> List[StandardizedEntry]:
        """Standardize document data."""
        entries = []

        for i, item in enumerate(data):
            entry = StandardizedEntry(
                id=item.get("id", f"document_{i}"),
                text=item.get("text", item.get("content", "")),
                timestamp=self._parse_timestamp(
                    item.get("timestamp", item.get("created_at"))
                ),
                source_type="documents",
                source_path=item.get("path"),
                metadata={
                    "filename": item.get("filename"),
                    "file_type": item.get("file_type", item.get("extension")),
                    "author": item.get("author"),
                    "title": item.get("title"),
                    "word_count": item.get("word_count"),
                    "page_count": item.get("page_count"),
                    "last_modified": item.get("last_modified"),
                },
            )
            entries.append(entry)

        return entries

    def _standardize_locations(
        self, data: List[Dict[str, Any]]
    ) -> List[StandardizedEntry]:
        """Standardize location data."""
        entries = []

        for i, item in enumerate(data):
            # Create text representation of location data
            text_content = self._create_location_text(item)

            entry = StandardizedEntry(
                id=item.get("id", f"location_{i}"),
                text=text_content,
                timestamp=self._parse_timestamp(item.get("timestamp")),
                source_type="locations",
                metadata={
                    "latitude": item.get("latitude", item.get("lat")),
                    "longitude": item.get("longitude", item.get("lng")),
                    "accuracy": item.get("accuracy"),
                    "address": item.get("address"),
                    "place_name": item.get("place_name"),
                    "activity": item.get("activity"),
                    "duration": item.get("duration"),
                },
            )
            entries.append(entry)

        return entries

    def _parse_timestamp(self, timestamp: Any) -> Optional[datetime]:
        """Parse various timestamp formats to datetime."""
        if timestamp is None:
            return None

        if isinstance(timestamp, datetime):
            return timestamp

        if isinstance(timestamp, str):
            # Try different formats
            formats = [
                "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%dT%H:%M:%S",
                "%Y-%m-%dT%H:%M:%SZ",
                "%Y-%m-%d",
                "%m/%d/%Y %H:%M:%S",
                "%d/%m/%Y %H:%M:%S",
            ]

            for fmt in formats:
                try:
                    return datetime.strptime(timestamp, fmt)
                except ValueError:
                    continue

        return None

    def _extract_photo_text(self, item: Dict[str, Any]) -> str:
        """Extract textual information from photo metadata."""
        text_parts = []

        # Add description if available
        if "description" in item:
            text_parts.append(item["description"])

        # Add location info
        if "location" in item:
            text_parts.append(f"Location: {item['location']}")

        # Add EXIF data insights
        exif = item.get("exif_data", {})
        if exif:
            if "camera" in exif:
                text_parts.append(f"Camera: {exif['camera']}")
            if "settings" in exif:
                text_parts.append(f"Settings: {exif['settings']}")

        # Add any OCR text
        if "ocr_text" in item:
            text_parts.append(f"Text in image: {item['ocr_text']}")

        return " | ".join(text_parts) if text_parts else "Photo taken"

    def _create_location_text(self, item: Dict[str, Any]) -> str:
        """Create text representation of location data."""
        text_parts = []

        if "place_name" in item:
            text_parts.append(f"At {item['place_name']}")
        elif "address" in item:
            text_parts.append(f"At {item['address']}")
        else:
            lat = item.get("latitude", item.get("lat"))
            lng = item.get("longitude", item.get("lng"))
            if lat and lng:
                text_parts.append(f"Location: {lat:.4f}, {lng:.4f}")

        if "activity" in item:
            text_parts.append(f"Activity: {item['activity']}")

        if "duration" in item:
            text_parts.append(f"Duration: {item['duration']} minutes")

        return " | ".join(text_parts) if text_parts else "Location data"


class CrossAnalyzerDataManager:
    """
    Manages standardized data for use across multiple analyzers.
    """

    def __init__(self):
        self.standardizer = DataStandardizer()
        self.data_cache: Dict[str, List[StandardizedEntry]] = {}
        self.analysis_results: Dict[str, List[AnalysisResult]] = {}

    def load_and_standardize(
        self, data_sources: Dict[str, List[Dict[str, Any]]]
    ) -> Dict[str, List[StandardizedEntry]]:
        """
        Load and standardize data from multiple sources.

        Args:
            data_sources: Dictionary mapping source types to their data

        Returns:
            Dictionary of standardized data by source type
        """
        standardized_data = {}

        for source_type, raw_data in data_sources.items():
            try:
                standardized_entries = self.standardizer.standardize_data(
                    raw_data, source_type
                )
                standardized_data[source_type] = standardized_entries
                self.data_cache[source_type] = standardized_entries
            except ValueError as e:
                print(f"Warning: Skipping unsupported source type '{source_type}': {e}")

        return standardized_data

    def get_all_entries(self) -> List[StandardizedEntry]:
        """Get all entries from all sources combined."""
        all_entries = []
        for entries in self.data_cache.values():
            all_entries.extend(entries)

        # Sort by timestamp if available
        all_entries.sort(key=lambda x: x.timestamp or datetime.min)
        return all_entries

    def get_entries_by_type(self, source_type: str) -> List[StandardizedEntry]:
        """Get entries of a specific source type."""
        return self.data_cache.get(source_type, [])

    def get_entries_by_content_type(self, content_type: str) -> List[StandardizedEntry]:
        """Get entries classified as a specific content type."""
        matching_entries = []
        for entries in self.data_cache.values():
            for entry in entries:
                if entry.content_type == content_type:
                    matching_entries.append(entry)

        return matching_entries

    def filter_entries(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        source_types: Optional[List[str]] = None,
        content_types: Optional[List[str]] = None,
        min_confidence: float = 0.0,
    ) -> List[StandardizedEntry]:
        """
        Filter entries based on various criteria.
        """
        filtered_entries = []

        for entries in self.data_cache.values():
            for entry in entries:
                # Date filter
                if start_date and entry.timestamp and entry.timestamp < start_date:
                    continue
                if end_date and entry.timestamp and entry.timestamp > end_date:
                    continue

                # Source type filter
                if source_types and entry.source_type not in source_types:
                    continue

                # Content type filter
                if content_types and entry.content_type not in content_types:
                    continue

                # Confidence filter
                if entry.confidence_score < min_confidence:
                    continue

                filtered_entries.append(entry)

        return filtered_entries

    def to_dataframe(
        self, entries: Optional[List[StandardizedEntry]] = None
    ) -> pd.DataFrame:
        """Convert standardized entries to pandas DataFrame for analysis."""
        if entries is None:
            entries = self.get_all_entries()

        data = []
        for entry in entries:
            row = {
                "id": entry.id,
                "text": entry.text,
                "timestamp": entry.timestamp,
                "source_type": entry.source_type,
                "source_path": entry.source_path,
                "content_type": entry.content_type,
                "confidence_score": entry.confidence_score,
                "word_count": entry.word_count,
                "char_count": entry.char_count,
                "sentiment_score": entry.sentiment_score,
            }

            # Add metadata as separate columns
            for key, value in entry.metadata.items():
                row[f"meta_{key}"] = value

            # Add emotional indicators
            for emotion, count in entry.emotional_indicators.items():
                row[f"emotion_{emotion}"] = count

            data.append(row)

        return pd.DataFrame(data)

    def add_analysis_result(self, result: AnalysisResult):
        """Add an analysis result to the collection."""
        if result.analyzer_name not in self.analysis_results:
            self.analysis_results[result.analyzer_name] = []

        self.analysis_results[result.analyzer_name].append(result)

    def get_analysis_results(
        self, analyzer_name: Optional[str] = None
    ) -> Dict[str, List[AnalysisResult]]:
        """Get analysis results, optionally filtered by analyzer."""
        if analyzer_name:
            return {analyzer_name: self.analysis_results.get(analyzer_name, [])}

        return self.analysis_results

    def generate_cross_analysis_insights(self) -> Dict[str, Any]:
        """Generate insights that combine data from multiple analyzers."""
        insights = {
            "data_overview": {
                "total_entries": len(self.get_all_entries()),
                "source_types": list(self.data_cache.keys()),
                "analyzers_run": list(self.analysis_results.keys()),
                "date_range": self._get_date_range(),
            },
            "cross_correlations": self._find_cross_correlations(),
            "temporal_insights": self._generate_temporal_insights(),
            "content_distribution": self._analyze_content_distribution(),
        }

        return insights

    def _get_date_range(self) -> Dict[str, Optional[str]]:
        """Get the date range of all data."""
        all_entries = self.get_all_entries()
        timestamps = [entry.timestamp for entry in all_entries if entry.timestamp]

        if not timestamps:
            return {"start": None, "end": None}

        return {
            "start": min(timestamps).isoformat(),
            "end": max(timestamps).isoformat(),
        }

    def _find_cross_correlations(self) -> Dict[str, Any]:
        """Find correlations between different data types."""
        # This would implement cross-analysis logic
        # For example, correlating workout data with mood entries
        return {}

    def _generate_temporal_insights(self) -> Dict[str, Any]:
        """Generate time-based insights across all data."""
        df = self.to_dataframe()

        if "timestamp" not in df.columns or df["timestamp"].isna().all():
            return {}

        df_with_dates = df[df["timestamp"].notna()].copy()
        df_with_dates["date"] = pd.to_datetime(df_with_dates["timestamp"]).dt.date

        daily_counts = df_with_dates.groupby("date").size()

        return {
            "busiest_day": {
                "date": str(daily_counts.idxmax()),
                "count": int(daily_counts.max()),
            },
            "chillest_day": {
                "date": str(daily_counts.idxmin()),
                "count": int(daily_counts.min()),
            },
            "average_daily_entries": round(daily_counts.mean(), 1),
            "total_active_days": len(daily_counts),
        }

    def _analyze_content_distribution(self) -> Dict[str, Any]:
        """Analyze distribution of content types."""
        df = self.to_dataframe()

        distribution = {
            "by_source_type": df["source_type"].value_counts().to_dict(),
            "by_content_type": (
                df["content_type"].value_counts().to_dict()
                if "content_type" in df.columns
                else {}
            ),
        }

        return distribution
