"""
Configuration Loader for Digital Life Wrapped Analyzers
Loads and manages configuration settings from YAML files
"""

import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path


class AnalyzerConfig:
    """Singleton configuration manager for analyzer settings."""

    _instance = None
    _config = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._config is None:
            self.load_config()

    def load_config(self, config_path: Optional[str] = None):
        """Load configuration from YAML file."""
        if config_path is None:
            # Default to config/analyzer_config.yaml
            base_dir = Path(__file__).parent.parent.parent  # Go up to project root
            config_path = base_dir / "config" / "analyzer_config.yaml"

        try:
            with open(config_path, "r") as f:
                self._config = yaml.safe_load(f)
        except FileNotFoundError:
            print(f"Configuration file not found at {config_path}. Using defaults.")
            self._config = self._get_default_config()
        except yaml.YAMLError as e:
            print(f"Error parsing configuration file: {e}. Using defaults.")
            self._config = self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration if file is not found."""
        return {
            "content_categorizer": {
                "confidence_thresholds": {
                    "workout": 0.3,
                    "journal": 0.25,
                    "todo": 0.4,
                    "project": 0.3,
                    "recurring_task": 0.35,
                },
                "scoring_weights": {
                    "keyword_match": 0.2,
                    "pattern_match": 0.3,
                    "measurement_match": 0.2,
                },
            },
            "workout_analyzer": {
                "min_category_mentions": 2,
                "intensity_thresholds": {"high": 0.8, "medium": 0.5, "low": 0.2},
                "performance": {
                    "improvement_threshold": 5,
                    "consistency_threshold": 0.7,
                },
            },
            "journal_analyzer": {
                "emotion": {
                    "min_word_count": 10,
                    "positive_threshold": 0.1,
                    "negative_threshold": -0.1,
                },
                "reflection": {
                    "deep_reflection_threshold": 0.3,
                    "min_entry_length": 50,
                },
            },
            "task_analyzer": {
                "task_detection": {"min_task_length": 5, "max_tasks_per_entry": 20},
                "productivity": {
                    "high_productivity_threshold": 15,
                    "low_productivity_threshold": 3,
                },
                "completion": {"good_completion_rate": 70, "poor_completion_rate": 40},
            },
            "project_analyzer": {
                "scope": {"small_project_indicators": 2, "large_project_indicators": 5},
                "success": {
                    "positive_sentiment_threshold": 0.6,
                    "challenge_threshold": 0.4,
                },
                "milestones": {"min_milestone_frequency": 0.2},
            },
            "daily_insights": {
                "activity": {
                    "busyness_weights": {
                        "activity_count": 0.4,
                        "entry_count": 0.4,
                        "word_count": 0.2,
                    },
                    "chill_weights": {
                        "low_activity": 0.3,
                        "few_entries": 0.3,
                        "low_intensity": 0.4,
                    },
                },
                "patterns": {
                    "min_days_for_analysis": 7,
                    "consistency_cv_threshold": 0.3,
                },
                "mood": {"positive_mood_threshold": 60, "mood_volatility_high": 0.5},
            },
            "cross_analysis": {
                "correlation": {"min_correlation": 0.3, "strong_correlation": 0.7},
                "min_data_points": 10,
                "min_overlap_days": 5,
            },
            "performance": {
                "batch_size": 1000,
                "max_memory_mb": 500,
                "enable_cache": True,
                "cache_ttl_seconds": 3600,
            },
            "output": {
                "verbose_logging": False,
                "include_debug_info": False,
                "max_sample_entries": 10,
                "max_insights_per_category": 20,
                "decimal_places": 2,
                "date_format": "%Y-%m-%d",
            },
        }

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.

        Args:
            key_path: Path to configuration key (e.g., 'content_categorizer.confidence_thresholds.workout')
            default: Default value if key is not found

        Returns:
            Configuration value or default
        """
        keys = key_path.split(".")
        value = self._config

        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
                if value is None:
                    return default
            else:
                return default

        return value

    def get_analyzer_config(self, analyzer_name: str) -> Dict[str, Any]:
        """Get configuration for a specific analyzer."""
        return self._config.get(analyzer_name, {})

    def update(self, key_path: str, value: Any):
        """Update configuration value at runtime."""
        keys = key_path.split(".")
        config = self._config

        # Navigate to the parent of the target key
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]

        # Set the value
        config[keys[-1]] = value

    def save_config(self, config_path: Optional[str] = None):
        """Save current configuration to file."""
        if config_path is None:
            base_dir = Path(__file__).parent.parent.parent
            config_path = base_dir / "config" / "analyzer_config.yaml"

        config_dir = os.path.dirname(str(config_path))
        if config_dir:
            os.makedirs(config_dir, exist_ok=True)

        with open(config_path, "w") as f:
            yaml.dump(self._config, f, default_flow_style=False, sort_keys=False)


# Global configuration instance
config = AnalyzerConfig()
