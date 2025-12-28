"""
Smart Content Categorizer for Digital Life Wrapped
Automatically categorizes content to determine what types of analysis and insights can be extracted
"""

import re
from typing import Dict, List, Set, Any, Optional
import pandas as pd

# Import configuration
try:
    from src.config.config_loader import config
except ImportError:
    config = None


class ContentCategorizer:
    """
    Smart categorizer that analyzes text content to identify what types of insights can be extracted.
    Detects patterns for workouts, journal entries, todos, projects, recurring tasks, etc.
    """

    def __init__(self, config_path: Optional[str] = None):
        # Load patterns from configuration or use defaults
        self.patterns = self._load_patterns_from_config()

        # Load scoring weights and emotion patterns from configuration
        self.scoring_weights = self._load_scoring_weights()
        self.emotion_patterns = self._load_emotion_patterns()
        self.activity_patterns = self._load_activity_patterns()

    def _load_patterns_from_config(self) -> Dict[str, Any]:
        """Load content type patterns from configuration."""
        if not config:
            return self._get_default_patterns()

        config_patterns = config.get("content_categorizer.patterns", {})
        if not config_patterns:
            return self._get_default_patterns()

        # Convert patterns from config format to the expected format
        patterns = {}

        for content_type, pattern_config in config_patterns.items():
            # Convert keywords list to set
            keywords = set(pattern_config.get("keywords", []))

            # Build pattern config
            pattern_data = {
                "keywords": keywords,
                "confidence_threshold": config.get(
                    f"content_categorizer.confidence_thresholds.{content_type}", 0.3
                ),
            }

            # Add specific pattern types if they exist
            for pattern_type in [
                "measurement_patterns",
                "personal_indicators",
                "task_patterns",
                "project_indicators",
                "frequency_patterns",
            ]:
                if pattern_type in pattern_config:
                    pattern_data[pattern_type] = pattern_config[pattern_type]

            patterns[content_type] = pattern_data

        return patterns

    def _load_scoring_weights(self) -> Dict[str, float]:
        """Load scoring weights from configuration."""
        if not config:
            return {
                "keyword_match": 0.2,
                "pattern_match": 0.3,
                "measurement_match": 0.2,
            }

        return {
            "keyword_match": config.get(
                "content_categorizer.scoring_weights.keyword_match", 0.2
            ),
            "pattern_match": config.get(
                "content_categorizer.scoring_weights.pattern_match", 0.3
            ),
            "measurement_match": config.get(
                "content_categorizer.scoring_weights.measurement_match", 0.2
            ),
        }

    def _load_emotion_patterns(self) -> Dict[str, Set[str]]:
        """Load emotion patterns from configuration."""
        if not config:
            return self._get_default_emotion_patterns()

        config_emotions = config.get("content_categorizer.emotion_patterns", {})
        if not config_emotions:
            return self._get_default_emotion_patterns()

        # Convert emotion pattern lists to sets
        emotion_patterns = {}
        for emotion_type, words in config_emotions.items():
            emotion_patterns[emotion_type] = (
                set(words) if isinstance(words, list) else set()
            )

        return emotion_patterns

    def _load_activity_patterns(self) -> Dict[str, Set[str]]:
        """Load activity patterns from configuration."""
        if not config:
            return self._get_default_activity_patterns()

        config_activities = config.get("content_categorizer.activity_patterns", {})
        if not config_activities:
            return self._get_default_activity_patterns()

        # Convert activity pattern lists to sets
        activity_patterns = {}
        for activity_type, words in config_activities.items():
            activity_patterns[activity_type] = (
                set(words) if isinstance(words, list) else set()
            )

        return activity_patterns

    def _get_default_patterns(self) -> Dict[str, Any]:
        """Get default patterns as fallback when config is not available."""
        return {
            "workout": {
                "keywords": {"gym", "workout", "exercise", "run", "fitness"},
                "measurement_patterns": [
                    r"\d+\s*(?:lb|lbs|kg|pounds?)",
                    r"\d+\s*(?:mile|miles|km)",
                ],
                "confidence_threshold": 0.3,
            },
            "journal": {
                "keywords": {"today", "feeling", "mood", "reflection", "thoughts"},
                "personal_indicators": [r"\bi\s+(?:feel|felt|am|was)"],
                "confidence_threshold": 0.25,
            },
        }

    def _get_default_emotion_patterns(self) -> Dict[str, Set[str]]:
        """Get default emotion patterns as fallback."""
        return {
            "positive": {"happy", "excited", "great", "good", "love", "enjoy"},
            "negative": {"sad", "angry", "frustrated", "bad", "problem"},
            "neutral": {"okay", "fine", "normal", "regular"},
        }

    def _get_default_activity_patterns(self) -> Dict[str, Set[str]]:
        """Get default activity patterns as fallback."""
        return {
            "productivity": {"productive", "work", "accomplished", "finished"},
            "leisure": {"relax", "fun", "enjoy", "vacation", "weekend"},
            "social": {"friends", "family", "social", "meeting"},
        }

    def add_custom_content_type(
        self, content_type: str, pattern_config: Dict[str, Any]
    ) -> None:
        """
        Add a new custom content type pattern dynamically.

        Args:
            content_type: Name of the new content type
            pattern_config: Dictionary with keywords, patterns, and threshold
        """
        if not isinstance(pattern_config, dict):
            raise ValueError("pattern_config must be a dictionary")

        # Ensure keywords are a set
        if "keywords" in pattern_config:
            pattern_config["keywords"] = set(pattern_config["keywords"])

        # Set default threshold if not provided
        if "confidence_threshold" not in pattern_config:
            pattern_config["confidence_threshold"] = 0.3

        self.patterns[content_type] = pattern_config
        print(f"Added custom content type: {content_type}")

    def get_available_content_types(self) -> List[str]:
        """Get list of all available content types."""
        return list(self.patterns.keys())

    def categorize_content(self, content: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze content and categorize it to determine what insights can be extracted.

        Args:
            content: List of content items with 'text', 'timestamp', and optional metadata

        Returns:
            Dictionary with categorization results and confidence scores
        """
        if not content:
            return {"error": "No content provided"}

        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(content)

        # Ensure we have text data
        if "text" not in df.columns:
            return {"error": "No text data found in content"}

        # Clean and prepare text
        df["clean_text"] = df["text"].apply(self._clean_text)
        df["text_lower"] = df["text"].str.lower()

        # Run categorization analysis
        categorization = {
            "total_items": len(content),
            "content_types": self._identify_content_types(df),
            "temporal_patterns": self._analyze_temporal_patterns(df),
            "emotional_analysis": self._analyze_emotional_content(df),
            "activity_patterns": self._detect_activity_patterns(df),
            "recommended_analyzers": [],
            "data_quality": self._assess_data_quality(df),
            "insights_potential": {},
        }

        # Determine recommended analyzers based on content types
        categorization["recommended_analyzers"] = self._recommend_analyzers(
            categorization["content_types"]
        )

        # Estimate insights potential
        categorization["insights_potential"] = self._estimate_insights_potential(
            categorization
        )

        return categorization

    def _clean_text(self, text: str) -> str:
        """Clean and normalize text for analysis."""
        if not isinstance(text, str):
            return ""

        # Remove extra whitespace and normalize
        text = re.sub(r"\s+", " ", text).strip()

        # Keep original formatting for better pattern matching
        return text

    def _identify_content_types(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Identify what types of content are present in the data."""
        content_types = {}

        for content_type, config in self.patterns.items():
            matches = self._find_content_matches(df, content_type, config)

            if matches["count"] > 0:
                content_types[content_type] = {
                    "count": matches["count"],
                    "percentage": round((matches["count"] / len(df)) * 100, 1),
                    "confidence": matches["confidence"],
                    "sample_entries": matches["samples"][:3],  # Top 3 examples
                    "patterns_found": matches["patterns_found"],
                }

        # Sort by count
        content_types = dict(
            sorted(content_types.items(), key=lambda x: x[1]["count"], reverse=True)
        )

        return content_types

    def _find_content_matches(
        self, df: pd.DataFrame, content_type: str, config: Dict
    ) -> Dict:
        """Find matches for a specific content type."""
        matches = {"count": 0, "confidence": 0.0, "samples": [], "patterns_found": []}

        keyword_matches = []
        pattern_matches = []

        for idx, row in df.iterrows():
            text_lower = str(row["text_lower"])
            original_text = str(row["text"])

            # Check for keyword matches
            keyword_score = self._calculate_keyword_score(
                text_lower, config["keywords"]
            )

            # Check for pattern matches
            pattern_score = 0
            if "measurement_patterns" in config:
                pattern_score += self._check_measurement_patterns(
                    original_text, config["measurement_patterns"]
                )
            if "personal_indicators" in config:
                pattern_score += self._check_pattern_indicators(
                    text_lower, config["personal_indicators"]
                )
            if "task_patterns" in config:
                pattern_score += self._check_pattern_indicators(
                    original_text, config["task_patterns"]
                )
            if "project_indicators" in config:
                pattern_score += self._check_pattern_indicators(
                    text_lower, config["project_indicators"]
                )
            if "frequency_patterns" in config:
                pattern_score += self._check_pattern_indicators(
                    text_lower, config["frequency_patterns"]
                )

            # Combined confidence score
            total_score = keyword_score + pattern_score

            if total_score >= config["confidence_threshold"]:
                matches["count"] += 1
                matches["samples"].append(
                    {
                        "text": original_text[:100]
                        + ("..." if len(original_text) > 100 else ""),
                        "score": round(total_score, 2),
                        "timestamp": row.get("timestamp", "unknown"),
                    }
                )

                if keyword_score > 0:
                    keyword_matches.append(keyword_score)
                if pattern_score > 0:
                    pattern_matches.append(pattern_score)

        # Calculate overall confidence
        if matches["count"] > 0:
            avg_keyword_score = (
                sum(keyword_matches) / len(keyword_matches) if keyword_matches else 0
            )
            avg_pattern_score = (
                sum(pattern_matches) / len(pattern_matches) if pattern_matches else 0
            )

            matches["confidence"] = round(
                (avg_keyword_score + avg_pattern_score) / 2, 2
            )

            if keyword_matches:
                matches["patterns_found"].append(
                    f"Keywords ({len(keyword_matches)} matches)"
                )
            if pattern_matches:
                matches["patterns_found"].append(
                    f"Patterns ({len(pattern_matches)} matches)"
                )

        # Sort samples by score
        matches["samples"] = sorted(
            matches["samples"], key=lambda x: x["score"], reverse=True
        )

        return matches

    def _calculate_keyword_score(self, text: str, keywords: Set[str]) -> float:
        """Calculate keyword match score for text."""
        if not text:
            return 0.0

        words = set(text.split())
        matches = len(words.intersection(keywords))

        # Normalize by text length and keyword density
        text_length = len(words)
        if text_length == 0:
            return 0.0

        score = (matches / text_length) * (matches / len(keywords)) * 10
        return min(score, 1.0)  # Cap at 1.0

    def _check_measurement_patterns(self, text: str, patterns: List[str]) -> float:
        """Check for measurement patterns in text."""
        score = 0.0
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            score += len(matches) * 0.2  # Each pattern match adds 0.2

        return min(score, 1.0)  # Cap at 1.0

    def _check_pattern_indicators(self, text: str, patterns: List[str]) -> float:
        """Check for specific pattern indicators."""
        score = 0.0
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                score += 0.3  # Each pattern match adds 0.3

        return min(score, 1.0)  # Cap at 1.0

    def _analyze_temporal_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze temporal patterns in the content."""
        temporal = {}

        if "timestamp" in df.columns:
            df_with_dates = df[df["timestamp"].notna()].copy()

            if not df_with_dates.empty:
                # Convert timestamps to datetime if they aren't already
                df_with_dates["timestamp"] = pd.to_datetime(
                    df_with_dates["timestamp"], errors="coerce"
                )
                df_with_dates = df_with_dates[df_with_dates["timestamp"].notna()]

                if not df_with_dates.empty:
                    # Daily patterns
                    df_with_dates["date"] = df_with_dates["timestamp"].dt.date
                    daily_counts = df_with_dates["date"].value_counts()

                    temporal["daily_activity"] = {
                        "total_days": len(daily_counts),
                        "busiest_day": {
                            "date": str(daily_counts.index[0]),
                            "count": int(daily_counts.iloc[0]),
                        },
                        "average_daily_entries": round(daily_counts.mean(), 1),
                        "most_active_days": [
                            {"date": str(date), "count": int(count)}
                            for date, count in daily_counts.head(5).items()
                        ],
                    }

                    # Weekly patterns
                    df_with_dates["weekday"] = df_with_dates["timestamp"].dt.day_name()
                    weekday_counts = df_with_dates["weekday"].value_counts()

                    temporal["weekly_patterns"] = {
                        "most_active_weekday": weekday_counts.index[0],
                        "weekday_distribution": {
                            day: int(count) for day, count in weekday_counts.items()
                        },
                    }

                    # Monthly patterns
                    df_with_dates["month"] = df_with_dates["timestamp"].dt.strftime(
                        "%Y-%m"
                    )
                    monthly_counts = df_with_dates["month"].value_counts()

                    temporal["monthly_patterns"] = {
                        "most_active_month": monthly_counts.index[0],
                        "monthly_distribution": {
                            month: int(count) for month, count in monthly_counts.items()
                        },
                    }

        return temporal

    def _analyze_emotional_content(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze emotional content and sentiment patterns."""
        emotional = {
            "positive_indicators": 0,
            "negative_indicators": 0,
            "neutral_indicators": 0,
            "emotional_entries": [],
            "sentiment_capable": False,
        }

        for idx, row in df.iterrows():
            text_lower = str(row["text_lower"])
            words = set(text_lower.split())

            pos_matches = len(words.intersection(self.emotion_patterns["positive"]))
            neg_matches = len(words.intersection(self.emotion_patterns["negative"]))
            neu_matches = len(words.intersection(self.emotion_patterns["neutral"]))

            emotional["positive_indicators"] += pos_matches
            emotional["negative_indicators"] += neg_matches
            emotional["neutral_indicators"] += neu_matches

            # If entry has significant emotional content, mark it
            total_emotional_words = pos_matches + neg_matches + neu_matches
            if total_emotional_words > 0:
                emotional["emotional_entries"].append(
                    {
                        "text": str(row["text"])[:100]
                        + ("..." if len(str(row["text"])) > 100 else ""),
                        "positive_score": pos_matches,
                        "negative_score": neg_matches,
                        "timestamp": row.get("timestamp", "unknown"),
                    }
                )

        # Determine if content is suitable for sentiment analysis
        total_emotional = (
            emotional["positive_indicators"]
            + emotional["negative_indicators"]
            + emotional["neutral_indicators"]
        )

        emotional["sentiment_capable"] = (
            total_emotional > len(df) * 0.1
        )  # At least 10% emotional content
        emotional["emotional_percentage"] = round(
            (len(emotional["emotional_entries"]) / len(df)) * 100, 1
        )

        # Sort emotional entries by emotional intensity
        emotional["emotional_entries"] = sorted(
            emotional["emotional_entries"],
            key=lambda x: x["positive_score"] + x["negative_score"],
            reverse=True,
        )[
            :5
        ]  # Keep top 5

        return emotional

    def _detect_activity_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Detect patterns that indicate different types of activities."""
        patterns = {}
        patterns["activity_indicators"] = {}

        # Use configurable activity patterns
        for category, words in self.activity_patterns.items():
            count = 0
            examples = []

            for idx, row in df.iterrows():
                text_lower = str(row["text_lower"])
                text_words = set(text_lower.split())
                matches = len(text_words.intersection(words))

                if matches > 0:
                    count += 1
                    if len(examples) < 3:
                        examples.append(
                            str(row["text"])[:80]
                            + ("..." if len(str(row["text"])) > 80 else "")
                        )

            if count > 0:
                patterns["activity_indicators"][category] = {
                    "count": count,
                    "percentage": round((count / len(df)) * 100, 1),
                    "examples": examples,
                }

        return patterns

    def _assess_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Assess the quality and completeness of the data."""
        quality = {}

        # Basic quality metrics
        total_entries = len(df)
        non_empty_text = len(df[df["text"].str.len() > 0])
        has_timestamps = "timestamp" in df.columns and df["timestamp"].notna().sum() > 0

        quality["completeness"] = {
            "total_entries": total_entries,
            "entries_with_text": non_empty_text,
            "text_completeness_percentage": (
                round((non_empty_text / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
            "has_timestamps": has_timestamps,
            "timestamp_coverage": (
                round((df["timestamp"].notna().sum() / total_entries) * 100, 1)
                if has_timestamps
                else 0
            ),
        }

        # Text quality metrics
        if non_empty_text > 0:
            avg_text_length = df[df["text"].str.len() > 0]["text"].str.len().mean()
            quality["text_quality"] = {
                "average_text_length": round(avg_text_length, 1),
                "very_short_entries": len(df[df["text"].str.len() < 10]),
                "substantial_entries": len(df[df["text"].str.len() > 50]),
                "quality_score": min(
                    avg_text_length / 20, 1.0
                ),  # Normalize to 0-1 scale
            }

        return quality

    def _recommend_analyzers(
        self, content_types: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Recommend analyzers based on detected content types."""
        recommendations = []

        # Always recommend basic text analysis if we have text
        recommendations.append(
            {
                "analyzer": "TextAnalyzer",
                "reason": "Basic text analysis and vocabulary insights",
                "priority": "high",
            }
        )

        # Recommend sentiment analysis if emotional content is detected
        if any(content_types.get(ct, {}).get("count", 0) > 0 for ct in ["journal"]):
            recommendations.append(
                {
                    "analyzer": "SentimentAnalyzer",
                    "reason": "Emotional and journal content detected",
                    "priority": "high",
                }
            )

        # Recommend specialized analyzers based on content types
        analyzer_mapping = {
            "workout": {
                "analyzer": "WorkoutAnalyzer",
                "reason": "Workout and fitness content detected",
                "priority": "medium",
            },
            "todo": {
                "analyzer": "TaskAnalyzer",
                "reason": "Task and todo patterns detected",
                "priority": "medium",
            },
            "project": {
                "analyzer": "ProjectAnalyzer",
                "reason": "Project and development content detected",
                "priority": "medium",
            },
            "recurring_task": {
                "analyzer": "RoutineAnalyzer",
                "reason": "Routine and recurring task patterns detected",
                "priority": "low",
            },
        }

        for content_type, details in content_types.items():
            if (
                content_type in analyzer_mapping and details.get("count", 0) > 5
            ):  # Only recommend if sufficient data
                recommendations.append(analyzer_mapping[content_type])

        return recommendations

    def _estimate_insights_potential(
        self, categorization: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Estimate what insights can be generated from this data."""
        potential = {}

        content_types = categorization.get("content_types", {})
        temporal = categorization.get("temporal_patterns", {})
        # quality = categorization.get("data_quality", {})

        # Estimate different types of insights
        insights = {
            "temporal_insights": {
                "possible": "timestamp" in temporal.get("daily_activity", {}),
                "confidence": (
                    "high"
                    if temporal.get("daily_activity", {}).get("total_days", 0) > 30
                    else "medium"
                ),
                "examples": [
                    "Busiest vs chillest days",
                    "Weekly patterns",
                    "Monthly trends",
                ],
            },
            "productivity_insights": {
                "possible": "productivity"
                in categorization.get("activity_patterns", {}).get(
                    "activity_indicators", {}
                ),
                "confidence": "medium",
                "examples": [
                    "Most productive periods",
                    "Work-life balance",
                    "Focus patterns",
                ],
            },
            "wellness_insights": {
                "possible": any(ct in content_types for ct in ["workout", "journal"]),
                "confidence": (
                    "high"
                    if content_types.get("workout", {}).get("count", 0) > 10
                    else "low"
                ),
                "examples": ["Workout frequency", "Mood patterns", "Health trends"],
            },
            "project_insights": {
                "possible": "project" in content_types,
                "confidence": (
                    "medium"
                    if content_types.get("project", {}).get("count", 0) > 5
                    else "low"
                ),
                "examples": [
                    "Project duration",
                    "Development patterns",
                    "Goal completion",
                ],
            },
        }

        # Overall insight potential score
        possible_count: int = len(
            [insight for insight in insights.values() if insight["possible"]]
        )
        high_confidence_count: int = len(
            [
                insight
                for insight in insights.values()
                if insight.get("confidence") == "high"
            ]
        )

        potential["insights"] = insights
        potential["overall_score"] = {
            "possible_insights": possible_count,
            "high_confidence_insights": high_confidence_count,
            "data_richness": (
                "high"
                if possible_count >= 3 and high_confidence_count >= 1
                else "medium" if possible_count >= 2 else "low"
            ),
        }

        return potential

    def generate_categorization_summary(
        self, categorization: Dict[str, Any]
    ) -> List[str]:
        """Generate a human-readable summary of the categorization results."""
        summary = []

        total_items = categorization.get("total_items", 0)
        content_types = categorization.get("content_types", {})

        summary.append(f"📊 Analyzed {total_items:,} items of content")

        if content_types:
            summary.append("\n🏷️ Content Types Detected:")
            for content_type, details in list(content_types.items())[:3]:  # Top 3
                count = details["count"]
                percentage = details["percentage"]
                confidence = details["confidence"]
                summary.append(
                    f"  • {content_type.title()}: {count} items ({percentage}%) - Confidence: {confidence:.1f}"
                )

        temporal = categorization.get("temporal_patterns", {})
        if "daily_activity" in temporal:
            busiest = temporal["daily_activity"].get("busiest_day", {})
            if busiest:
                summary.append(
                    f"\n📅 Busiest day: {busiest['date']} ({busiest['count']} entries)"
                )

        potential = categorization.get("insights_potential", {})
        if "overall_score" in potential:
            richness = potential["overall_score"]["data_richness"]
            summary.append(f"\n✨ Data richness: {richness}")

        recommendations = categorization.get("recommended_analyzers", [])
        if recommendations:
            summary.append(
                f"\n🔧 Recommended analyzers: {len(recommendations)} suggested"
            )

        return summary
