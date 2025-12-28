"""
Daily Activity Insights Analyzer for Digital Life Wrapped
Analyzes daily patterns to identify busiest/chillest days, activity rhythms, and temporal insights
"""

from typing import Dict, List, Any
from collections import defaultdict, Counter
import pandas as pd
import numpy as np
from datetime import date


class DailyInsightsAnalyzer:
    """
    Analyzes daily activity patterns to provide comprehensive temporal insights.
    Identifies busiest/chillest days, activity rhythms, and behavioral patterns.
    """

    def __init__(self):
        # Activity intensity indicators
        self.intensity_indicators = {
            "high_intensity": {
                "busy",
                "hectic",
                "overwhelming",
                "packed",
                "intense",
                "non-stop",
                "rushed",
                "stressful",
                "productive",
                "accomplished",
                "active",
                "energetic",
                "focused",
                "driven",
                "motivated",
                "efficient",
            },
            "low_intensity": {
                "quiet",
                "peaceful",
                "relaxed",
                "calm",
                "chill",
                "slow",
                "lazy",
                "restful",
                "easy",
                "gentle",
                "leisurely",
                "tranquil",
                "serene",
                "mellow",
                "laid-back",
                "unhurried",
                "casual",
            },
            "moderate_intensity": {
                "normal",
                "regular",
                "typical",
                "standard",
                "usual",
                "average",
                "moderate",
                "balanced",
                "steady",
                "consistent",
                "routine",
            },
        }

        # Activity type indicators
        self.activity_types = {
            "work": {
                "work",
                "office",
                "meeting",
                "project",
                "deadline",
                "client",
                "boss",
                "colleague",
                "presentation",
                "email",
                "call",
                "business",
            },
            "social": {
                "friends",
                "family",
                "party",
                "dinner",
                "lunch",
                "social",
                "gathering",
                "event",
                "celebration",
                "visit",
                "hang out",
                "meet",
            },
            "personal": {
                "home",
                "personal",
                "self-care",
                "relax",
                "rest",
                "sleep",
                "hobby",
                "read",
                "watch",
                "listen",
                "think",
                "reflect",
            },
            "health": {
                "exercise",
                "gym",
                "workout",
                "run",
                "walk",
                "bike",
                "yoga",
                "doctor",
                "health",
                "medical",
                "therapy",
                "wellness",
            },
            "creative": {
                "create",
                "write",
                "draw",
                "paint",
                "design",
                "art",
                "music",
                "photography",
                "craft",
                "make",
                "build",
                "creative",
            },
            "learning": {
                "learn",
                "study",
                "read",
                "course",
                "class",
                "research",
                "practice",
                "skill",
                "education",
                "training",
                "tutorial",
            },
            "household": {
                "clean",
                "cooking",
                "laundry",
                "shopping",
                "groceries",
                "chores",
                "organize",
                "maintenance",
                "repair",
                "garden",
            },
            "travel": {
                "travel",
                "trip",
                "vacation",
                "flight",
                "drive",
                "commute",
                "journey",
                "explore",
                "visit",
                "destination",
                "adventure",
            },
        }

        # Mood indicators
        self.mood_indicators = {
            "positive": {
                "happy",
                "joyful",
                "excited",
                "content",
                "grateful",
                "optimistic",
                "energetic",
                "motivated",
                "inspired",
                "confident",
                "peaceful",
                "satisfied",
                "accomplished",
                "proud",
                "blessed",
                "amazing",
            },
            "negative": {
                "sad",
                "frustrated",
                "angry",
                "stressed",
                "anxious",
                "tired",
                "overwhelmed",
                "disappointed",
                "worried",
                "upset",
                "annoyed",
                "exhausted",
                "depressed",
                "lonely",
                "bored",
                "irritated",
            },
            "neutral": {
                "okay",
                "fine",
                "normal",
                "average",
                "typical",
                "regular",
                "stable",
                "calm",
                "quiet",
                "steady",
                "balanced",
                "routine",
            },
        }

        # Energy level indicators
        self.energy_indicators = {
            "high_energy": {
                "energetic",
                "active",
                "vibrant",
                "dynamic",
                "lively",
                "enthusiastic",
                "vigorous",
                "peppy",
                "spirited",
                "animated",
            },
            "low_energy": {
                "tired",
                "exhausted",
                "drained",
                "weary",
                "fatigued",
                "sluggish",
                "lethargic",
                "worn out",
                "sleepy",
                "depleted",
            },
            "moderate_energy": {
                "steady",
                "balanced",
                "consistent",
                "stable",
                "normal",
                "regular",
                "moderate",
                "even",
                "calm",
                "composed",
            },
        }

    def analyze_daily_patterns(self, entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze daily activity patterns from standardized entries.

        Args:
            entries: List of standardized entries with timestamp and text data

        Returns:
            Comprehensive daily insights analysis results
        """
        if not entries:
            return {"error": "No daily activity data provided"}

        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(
            [
                {
                    "id": entry.get("id", ""),
                    "text": entry.get("text", ""),
                    "timestamp": entry.get("timestamp"),
                    "source_type": entry.get("source_type", ""),
                    "metadata": entry.get("metadata", {}),
                }
                for entry in entries
            ]
        )

        # Filter entries with timestamps
        df_with_dates = df[df["timestamp"].notna()].copy()
        if df_with_dates.empty:
            return {"error": "No timestamped entries found"}

        # Convert timestamps and extract daily information
        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])
        df_with_dates = self._extract_daily_info(df_with_dates)

        insights = {
            "analysis_period": self._get_analysis_period(df_with_dates),
            "daily_overview": self._analyze_daily_overview(df_with_dates),
            "busiest_days": self._identify_busiest_days(df_with_dates),
            "chillest_days": self._identify_chillest_days(df_with_dates),
            "weekly_patterns": self._analyze_weekly_patterns(df_with_dates),
            "activity_rhythms": self._analyze_activity_rhythms(df_with_dates),
            "mood_patterns": self._analyze_daily_mood_patterns(df_with_dates),
            "energy_patterns": self._analyze_energy_patterns(df_with_dates),
            "activity_type_distribution": self._analyze_activity_types(df_with_dates),
            "temporal_insights": self._analyze_temporal_insights(df_with_dates),
            "lifestyle_insights": self._analyze_lifestyle_patterns(df_with_dates),
            "seasonal_patterns": self._analyze_seasonal_patterns(df_with_dates),
            "recommendations": self._generate_daily_insights_recommendations(
                df_with_dates
            ),
        }

        return insights

    def _extract_daily_info(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract daily information from entries."""
        df["date"] = df["timestamp"].dt.date
        df["weekday"] = df["timestamp"].dt.day_name()
        df["hour"] = df["timestamp"].dt.hour
        df["week"] = df["timestamp"].dt.isocalendar().week
        df["month"] = df["timestamp"].dt.month
        df["day_of_year"] = df["timestamp"].dt.dayofyear

        # Analyze each entry
        df["intensity_level"] = df["text"].apply(self._analyze_intensity)
        df["primary_mood"] = df["text"].apply(self._analyze_mood)
        df["energy_level"] = df["text"].apply(self._analyze_energy)
        df["activity_types"] = df["text"].apply(self._extract_activity_types)
        df["activity_count"] = df["text"].apply(self._count_activities)
        df["word_count"] = df["text"].str.split().str.len()

        return df

    def _analyze_intensity(self, text: str) -> str:
        """Analyze the intensity level described in text."""
        if not isinstance(text, str):
            return "moderate"

        words = set(text.lower().split())

        high_score = len(
            words.intersection(self.intensity_indicators["high_intensity"])
        )
        low_score = len(words.intersection(self.intensity_indicators["low_intensity"]))
        moderate_score = len(
            words.intersection(self.intensity_indicators["moderate_intensity"])
        )

        if high_score > max(low_score, moderate_score):
            return "high"
        elif low_score > max(high_score, moderate_score):
            return "low"
        else:
            return "moderate"

    def _analyze_mood(self, text: str) -> str:
        """Analyze the primary mood described in text."""
        if not isinstance(text, str):
            return "neutral"

        words = set(text.lower().split())

        positive_score = len(words.intersection(self.mood_indicators["positive"]))
        negative_score = len(words.intersection(self.mood_indicators["negative"]))

        if positive_score > negative_score:
            return "positive"
        elif negative_score > positive_score:
            return "negative"
        else:
            return "neutral"

    def _analyze_energy(self, text: str) -> str:
        """Analyze the energy level described in text."""
        if not isinstance(text, str):
            return "moderate"

        words = set(text.lower().split())

        high_score = len(words.intersection(self.energy_indicators["high_energy"]))
        low_score = len(words.intersection(self.energy_indicators["low_energy"]))

        if high_score > low_score:
            return "high"
        elif low_score > high_score:
            return "low"
        else:
            return "moderate"

    def _extract_activity_types(self, text: str) -> List[str]:
        """Extract activity types mentioned in text."""
        if not isinstance(text, str):
            return []

        words = set(text.lower().split())
        found_activities = []

        for activity_type, keywords in self.activity_types.items():
            if words.intersection(keywords):
                found_activities.append(activity_type)

        return found_activities

    def _count_activities(self, text: str) -> int:
        """Count the number of distinct activities mentioned in text."""
        if not isinstance(text, str):
            return 0

        # Simple heuristic: count action words and significant nouns
        activity_indicators = {
            "went",
            "did",
            "had",
            "made",
            "took",
            "got",
            "saw",
            "met",
            "finished",
            "started",
            "worked",
            "played",
            "watched",
            "read",
            "called",
            "visited",
            "bought",
            "cooked",
            "cleaned",
            "wrote",
        }

        words = text.lower().split()
        activity_count = len([word for word in words if word in activity_indicators])

        # Count sentences as a proxy for distinct activities
        sentence_count = len([s for s in text.split(".") if s.strip()])

        # Return the higher of the two estimates, capped at reasonable maximum
        return min(max(activity_count, sentence_count), 20)

    def _get_analysis_period(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get the analysis period information."""
        return {
            "start_date": df["timestamp"].min().date().isoformat(),
            "end_date": df["timestamp"].max().date().isoformat(),
            "total_days": len(df["date"].unique()),
            "total_entries": len(df),
            "entries_per_day": (
                round(len(df) / len(df["date"].unique()), 1)
                if df["date"].nunique() > 0
                else 0
            ),
        }

    def _analyze_daily_overview(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze overall daily activity patterns."""
        # Group by date to get daily metrics
        daily_metrics = (
            df.groupby("date")
            .agg(
                {
                    "activity_count": "sum",
                    "word_count": "sum",
                    "timestamp": "count",  # This counts documents per day
                    "intensity_level": lambda x: (
                        x.mode().iloc[0] if not x.empty else "moderate"
                    ),
                    "primary_mood": lambda x: (
                        x.mode().iloc[0] if not x.empty else "neutral"
                    ),
                    "energy_level": lambda x: (
                        x.mode().iloc[0] if not x.empty else "moderate"
                    ),
                }
            )
            .reset_index()
        )

        overview = {
            "average_daily_activities": round(
                daily_metrics["activity_count"].mean(), 1
            ),
            "most_active_single_day": {
                "date": daily_metrics.loc[
                    daily_metrics["activity_count"].idxmax(), "date"
                ].isoformat(),
                "activity_count": int(daily_metrics["activity_count"].max()),
            },
            "most_reflective_day": {
                "date": daily_metrics.loc[
                    daily_metrics["word_count"].idxmax(), "date"
                ].isoformat(),
                "word_count": int(daily_metrics["word_count"].max()),
            },
            "intensity_distribution": {
                "high_intensity_days": len(
                    daily_metrics[daily_metrics["intensity_level"] == "high"]
                ),
                "moderate_intensity_days": len(
                    daily_metrics[daily_metrics["intensity_level"] == "moderate"]
                ),
                "low_intensity_days": len(
                    daily_metrics[daily_metrics["intensity_level"] == "low"]
                ),
            },
            "mood_distribution": {
                "positive_days": len(
                    daily_metrics[daily_metrics["primary_mood"] == "positive"]
                ),
                "neutral_days": len(
                    daily_metrics[daily_metrics["primary_mood"] == "neutral"]
                ),
                "negative_days": len(
                    daily_metrics[daily_metrics["primary_mood"] == "negative"]
                ),
            },
        }

        return overview

    def _identify_busiest_days(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Identify and analyze the busiest days."""
        # Calculate daily activity scores
        daily_scores = (
            df.groupby("date")
            .agg(
                {
                    "activity_count": "sum",
                    "word_count": "sum",
                    "timestamp": "count",  # Number of entries
                }
            )
            .reset_index()
        )

        # Create composite busyness score
        # Normalize each metric and combine
        daily_scores["activity_norm"] = (
            daily_scores["activity_count"] / daily_scores["activity_count"].max()
            if daily_scores["activity_count"].max() > 0
            else 0
        )
        daily_scores["entries_norm"] = (
            daily_scores["timestamp"] / daily_scores["timestamp"].max()
            if daily_scores["timestamp"].max() > 0
            else 0
        )
        daily_scores["words_norm"] = (
            daily_scores["word_count"] / daily_scores["word_count"].max()
            if daily_scores["word_count"].max() > 0
            else 0
        )

        daily_scores["busyness_score"] = (
            daily_scores["activity_norm"] * 0.4
            + daily_scores["entries_norm"] * 0.4
            + daily_scores["words_norm"] * 0.2
        )

        # Get busiest days
        busiest_days = daily_scores.nlargest(5, "busyness_score")

        busiest_analysis = {"top_busiest_days": []}

        for _, day in busiest_days.iterrows():
            day_date = day["date"]
            day_entries = df[df["date"] == day_date]

            # Get day characteristics
            intensity_counts = day_entries["intensity_level"].value_counts()
            mood_counts = day_entries["primary_mood"].value_counts()
            activity_types = []
            for types_list in day_entries["activity_types"]:
                activity_types.extend(types_list)
            activity_type_counts = Counter(activity_types)

            busiest_analysis["top_busiest_days"].append(
                {
                    "date": day_date.isoformat(),
                    "busyness_score": round(day["busyness_score"], 3),
                    "total_activities": int(day["activity_count"]),
                    "document_count": int(day["timestamp"]),
                    "dominant_intensity": (
                        intensity_counts.index[0]
                        if len(intensity_counts) > 0
                        else "unknown"
                    ),
                    "dominant_mood": (
                        mood_counts.index[0] if len(mood_counts) > 0 else "unknown"
                    ),
                    "primary_activities": [
                        {"type": activity, "count": count}
                        for activity, count in activity_type_counts.most_common(3)
                    ],
                    "sample_entries": [
                        entry[:100] + ("..." if len(entry) > 100 else "")
                        for entry in day_entries["text"].head(2).tolist()
                    ],
                }
            )

        # Analyze patterns in busiest days
        busiest_analysis["busiest_day_patterns"] = self._analyze_busiest_day_patterns(
            df, busiest_days["date"].tolist()
        )

        return busiest_analysis

    def _analyze_busiest_day_patterns(
        self, df: pd.DataFrame, busiest_dates: List[date]
    ) -> Dict[str, Any]:
        """Analyze patterns in the busiest days."""
        busiest_entries = df[df["date"].isin(busiest_dates)]

        if busiest_entries.empty:
            return {}

        patterns = {}

        # Day of week analysis
        weekday_counts = busiest_entries["weekday"].value_counts()
        patterns["most_common_busy_weekday"] = (
            weekday_counts.index[0] if len(weekday_counts) > 0 else "unknown"
        )

        # Time of day analysis
        hour_counts = busiest_entries["hour"].value_counts()
        patterns["peak_busy_hours"] = [
            {"hour": int(hour), "count": int(count)}
            for hour, count in hour_counts.head(3).items()
        ]

        # Activity type analysis
        all_activity_types = []
        for types_list in busiest_entries["activity_types"]:
            all_activity_types.extend(types_list)

        if all_activity_types:
            activity_counts = Counter(all_activity_types)
            patterns["common_busy_day_activities"] = [
                {"activity": activity, "frequency": count}
                for activity, count in activity_counts.most_common(5)
            ]

        # Mood and energy on busy days
        patterns["busy_day_mood_profile"] = (
            busiest_entries["primary_mood"].value_counts().to_dict()
        )
        patterns["busy_day_energy_profile"] = (
            busiest_entries["energy_level"].value_counts().to_dict()
        )

        return patterns

    def _identify_chillest_days(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Identify and analyze the chillest/most relaxed days."""
        # Calculate daily chill scores (inverse of busyness)
        daily_scores = (
            df.groupby("date")
            .agg(
                {
                    "activity_count": "sum",
                    "word_count": "sum",
                    "timestamp": "count",
                    "intensity_level": lambda x: (x == "low").sum()
                    / len(x),  # Proportion of low-intensity entries
                }
            )
            .reset_index()
        )

        # Create composite chill score
        daily_scores["low_activity_norm"] = (
            1 - (daily_scores["activity_count"] / daily_scores["activity_count"].max())
            if daily_scores["activity_count"].max() > 0
            else 0
        )
        daily_scores["low_entries_norm"] = (
            1 - (daily_scores["timestamp"] / daily_scores["timestamp"].max())
            if daily_scores["timestamp"].max() > 0
            else 0
        )

        daily_scores["chill_score"] = (
            daily_scores["low_activity_norm"] * 0.3
            + daily_scores["low_entries_norm"] * 0.3
            + daily_scores["intensity_level"] * 0.4  # Higher weight on low intensity
        )

        # Get chillest days
        chillest_days = daily_scores.nlargest(5, "chill_score")

        chill_analysis = {"top_chillest_days": []}

        for _, day in chillest_days.iterrows():
            day_date = day["date"]
            day_entries = df[df["date"] == day_date]

            # Get day characteristics
            intensity_counts = day_entries["intensity_level"].value_counts()
            mood_counts = day_entries["primary_mood"].value_counts()
            activity_types = []
            for types_list in day_entries["activity_types"]:
                activity_types.extend(types_list)
            activity_type_counts = Counter(activity_types)

            chill_analysis["top_chillest_days"].append(
                {
                    "date": day_date.isoformat(),
                    "chill_score": round(day["chill_score"], 3),
                    "total_activities": int(day["activity_count"]),
                    "document_count": int(day["timestamp"]),
                    "dominant_intensity": (
                        intensity_counts.index[0]
                        if len(intensity_counts) > 0
                        else "unknown"
                    ),
                    "dominant_mood": (
                        mood_counts.index[0] if len(mood_counts) > 0 else "unknown"
                    ),
                    "primary_activities": [
                        {"type": activity, "count": count}
                        for activity, count in activity_type_counts.most_common(3)
                    ],
                    "sample_entries": [
                        entry[:100] + ("..." if len(entry) > 100 else "")
                        for entry in day_entries["text"].head(2).tolist()
                    ],
                }
            )

        # Analyze patterns in chillest days
        chill_analysis["chill_day_patterns"] = self._analyze_chill_day_patterns(
            df, chillest_days["date"].tolist()
        )

        return chill_analysis

    def _analyze_chill_day_patterns(
        self, df: pd.DataFrame, chill_dates: List[date]
    ) -> Dict[str, Any]:
        """Analyze patterns in the chillest days."""
        chill_entries = df[df["date"].isin(chill_dates)]

        if chill_entries.empty:
            return {}

        patterns = {}

        # Day of week analysis
        weekday_counts = chill_entries["weekday"].value_counts()
        patterns["most_common_chill_weekday"] = (
            weekday_counts.index[0] if len(weekday_counts) > 0 else "unknown"
        )

        # Activity type analysis
        all_activity_types = []
        for types_list in chill_entries["activity_types"]:
            all_activity_types.extend(types_list)

        if all_activity_types:
            activity_counts = Counter(all_activity_types)
            patterns["common_chill_day_activities"] = [
                {"activity": activity, "frequency": count}
                for activity, count in activity_counts.most_common(5)
            ]

        # Mood and energy on chill days
        patterns["chill_day_mood_profile"] = (
            chill_entries["primary_mood"].value_counts().to_dict()
        )
        patterns["chill_day_energy_profile"] = (
            chill_entries["energy_level"].value_counts().to_dict()
        )

        return patterns

    def _analyze_weekly_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze weekly activity patterns."""
        weekly_patterns = {}

        # Activity by day of week
        weekday_activity = df.groupby("weekday")["activity_count"].sum()
        weekly_patterns["activity_by_weekday"] = {
            day: int(count) for day, count in weekday_activity.items()
        }

        weekly_patterns["most_active_weekday"] = weekday_activity.idxmax()
        weekly_patterns["least_active_weekday"] = weekday_activity.idxmin()

        # Mood by day of week
        weekday_mood = (
            df.groupby("weekday")["primary_mood"]
            .apply(lambda x: x.value_counts().to_dict())
            .to_dict()
        )
        weekly_patterns["mood_by_weekday"] = weekday_mood

        # Intensity by day of week
        weekday_intensity = df.groupby("weekday")["intensity_level"].apply(
            lambda x: (x == "high").mean()
        )
        weekly_patterns["intensity_by_weekday"] = {
            day: round(intensity, 2) for day, intensity in weekday_intensity.items()
        }

        # Weekend vs weekday analysis
        weekend_days = ["Saturday", "Sunday"]
        weekday_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

        weekend_data = df[df["weekday"].isin(weekend_days)]
        weekday_data = df[df["weekday"].isin(weekday_days)]

        weekly_patterns["weekend_vs_weekday"] = {
            "weekend_avg_activities": (
                round(weekend_data["activity_count"].mean(), 1)
                if not weekend_data.empty
                else 0
            ),
            "weekday_avg_activities": (
                round(weekday_data["activity_count"].mean(), 1)
                if not weekday_data.empty
                else 0
            ),
            "weekend_mood_positive_rate": (
                round((weekend_data["primary_mood"] == "positive").mean() * 100, 1)
                if not weekend_data.empty
                else 0
            ),
            "weekday_mood_positive_rate": (
                round((weekday_data["primary_mood"] == "positive").mean() * 100, 1)
                if not weekday_data.empty
                else 0
            ),
        }

        return weekly_patterns

    def _analyze_activity_rhythms(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze daily and weekly activity rhythms."""
        rhythms = {}

        # Hourly activity patterns
        hourly_activity = df.groupby("hour")["activity_count"].mean()
        rhythms["hourly_activity_rhythm"] = {
            int(hour): round(avg_activity, 1)
            for hour, avg_activity in hourly_activity.items()
        }

        # Peak activity times
        peak_hours = hourly_activity.nlargest(3)
        rhythms["peak_activity_hours"] = [
            {"hour": int(hour), "avg_activities": round(activity, 1)}
            for hour, activity in peak_hours.items()
        ]

        # Morning vs Evening person analysis
        morning_hours = range(6, 12)
        afternoon_hours = range(12, 18)
        evening_hours = range(18, 24)

        morning_activity = df[df["hour"].isin(morning_hours)]["activity_count"].sum()
        afternoon_activity = df[df["hour"].isin(afternoon_hours)][
            "activity_count"
        ].sum()
        evening_activity = df[df["hour"].isin(evening_hours)]["activity_count"].sum()

        total_day_activity = morning_activity + afternoon_activity + evening_activity

        if total_day_activity > 0:
            rhythms["daily_rhythm_profile"] = {
                "morning_activity_percentage": round(
                    (morning_activity / total_day_activity) * 100, 1
                ),
                "afternoon_activity_percentage": round(
                    (afternoon_activity / total_day_activity) * 100, 1
                ),
                "evening_activity_percentage": round(
                    (evening_activity / total_day_activity) * 100, 1
                ),
                "peak_period": max(
                    [
                        ("morning", morning_activity),
                        ("afternoon", afternoon_activity),
                        ("evening", evening_activity),
                    ],
                    key=lambda x: x[1],
                )[0],
            }

        # Activity consistency
        daily_activity = df.groupby("date")["activity_count"].sum()
        rhythms["activity_consistency"] = {
            "coefficient_of_variation": (
                round(daily_activity.std() / daily_activity.mean(), 2)
                if daily_activity.mean() > 0
                else 0
            ),
            "consistency_rating": self._rate_consistency(
                daily_activity.std() / daily_activity.mean()
                if daily_activity.mean() > 0
                else float("inf")
            ),
        }

        return rhythms

    def _rate_consistency(self, cv: float) -> str:
        """Rate consistency based on coefficient of variation."""
        if cv < 0.3:
            return "very_consistent"
        elif cv < 0.5:
            return "consistent"
        elif cv < 0.8:
            return "somewhat_variable"
        else:
            return "highly_variable"

    def _analyze_daily_mood_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze daily mood patterns and trends."""
        mood_patterns = {}

        # Overall mood distribution
        mood_distribution = df["primary_mood"].value_counts(normalize=True) * 100
        mood_patterns["overall_mood_distribution"] = {
            mood: round(percentage, 1) for mood, percentage in mood_distribution.items()
        }

        # Mood by time of day
        hourly_mood = df.groupby("hour")["primary_mood"].apply(
            lambda x: (x == "positive").mean() * 100
        )
        mood_patterns["mood_by_hour"] = {
            int(hour): round(pos_percentage, 1)
            for hour, pos_percentage in hourly_mood.items()
        }

        # Best and worst mood times
        mood_patterns["peak_mood_hour"] = (
            int(hourly_mood.idxmax()) if not hourly_mood.empty else None
        )
        mood_patterns["lowest_mood_hour"] = (
            int(hourly_mood.idxmin()) if not hourly_mood.empty else None
        )

        # Mood trends over time
        if len(df["date"].unique()) > 7:  # Only if we have enough data
            daily_mood_score = df.groupby("date").apply(
                self._calculate_daily_mood_score
            )
            mood_patterns["mood_trend"] = self._calculate_mood_trend(daily_mood_score)

        return mood_patterns

    def _calculate_daily_mood_score(self, day_df: pd.DataFrame) -> float:
        """Calculate a numerical mood score for a day."""
        mood_scores = {"positive": 1, "neutral": 0, "negative": -1}
        scores = [mood_scores.get(mood, 0) for mood in day_df["primary_mood"]]
        return np.mean(scores) if scores else 0

    def _calculate_mood_trend(self, daily_mood_scores: pd.Series) -> Dict[str, Any]:
        """Calculate mood trend over time."""
        if len(daily_mood_scores) < 3:
            return {"trend": "insufficient_data"}

        # Simple linear trend
        x = np.arange(len(daily_mood_scores))
        slope = np.polyfit(x, daily_mood_scores.values, 1)[0]

        trend_direction = (
            "improving" if slope > 0.01 else "declining" if slope < -0.01 else "stable"
        )

        return {
            "trend": trend_direction,
            "slope": round(slope, 4),
            "average_mood_score": round(daily_mood_scores.mean(), 2),
            "mood_volatility": round(daily_mood_scores.std(), 2),
        }

    def _analyze_energy_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze daily energy level patterns."""
        energy_patterns = {}

        # Energy distribution
        energy_distribution = df["energy_level"].value_counts(normalize=True) * 100
        energy_patterns["energy_distribution"] = {
            level: round(percentage, 1)
            for level, percentage in energy_distribution.items()
        }

        # Energy by time of day
        hourly_energy = df.groupby("hour")["energy_level"].apply(
            lambda x: (x == "high").mean() * 100
        )
        energy_patterns["high_energy_by_hour"] = {
            int(hour): round(percentage, 1)
            for hour, percentage in hourly_energy.items()
        }

        # Peak energy times
        peak_energy_hours = hourly_energy.nlargest(3)
        energy_patterns["peak_energy_hours"] = [
            {"hour": int(hour), "high_energy_percentage": round(percentage, 1)}
            for hour, percentage in peak_energy_hours.items()
        ]

        # Energy vs activity correlation
        activity_energy_corr = df.groupby("energy_level")["activity_count"].mean()
        energy_patterns["energy_activity_correlation"] = {
            level: round(avg_activities, 1)
            for level, avg_activities in activity_energy_corr.items()
        }

        return energy_patterns

    def _analyze_activity_types(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze distribution and patterns of activity types."""
        # Extract all activity types
        all_activity_types = []
        for types_list in df["activity_types"]:
            all_activity_types.extend(types_list)

        if not all_activity_types:
            return {"error": "No activity types detected"}

        activity_type_analysis = {}

        # Overall distribution
        activity_counts = Counter(all_activity_types)
        activity_type_analysis["overall_distribution"] = [
            {
                "activity_type": activity,
                "count": count,
                "percentage": round((count / len(all_activity_types)) * 100, 1),
            }
            for activity, count in activity_counts.most_common()
        ]

        # Activity types by day of week
        weekday_activities = defaultdict(list)
        for _, row in df.iterrows():
            for activity in row["activity_types"]:
                weekday_activities[row["weekday"]].append(activity)

        activity_type_analysis["by_weekday"] = {}
        for weekday, activities in weekday_activities.items():
            activity_counts_day = Counter(activities)
            activity_type_analysis["by_weekday"][weekday] = [
                {"activity_type": activity, "count": count}
                for activity, count in activity_counts_day.most_common(3)
            ]

        # Activity types by time of day
        morning_activities = []
        afternoon_activities = []
        evening_activities = []

        for _, row in df.iterrows():
            hour = row["hour"]
            activities = row["activity_types"]

            if 6 <= hour < 12:
                morning_activities.extend(activities)
            elif 12 <= hour < 18:
                afternoon_activities.extend(activities)
            elif 18 <= hour < 24:
                evening_activities.extend(activities)

        activity_type_analysis["by_time_of_day"] = {
            "morning": [
                {"activity": a, "count": c}
                for a, c in Counter(morning_activities).most_common(3)
            ],
            "afternoon": [
                {"activity": a, "count": c}
                for a, c in Counter(afternoon_activities).most_common(3)
            ],
            "evening": [
                {"activity": a, "count": c}
                for a, c in Counter(evening_activities).most_common(3)
            ],
        }

        return activity_type_analysis

    def _analyze_temporal_insights(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze various temporal insights and patterns."""
        temporal_insights = {}

        # Monthly patterns
        if len(df["month"].unique()) > 1:
            monthly_activity = df.groupby("month")["activity_count"].mean()
            temporal_insights["monthly_patterns"] = {
                "most_active_month": int(monthly_activity.idxmax()),
                "least_active_month": int(monthly_activity.idxmin()),
                "seasonal_variation": round(monthly_activity.std(), 1),
            }

        # Day of year patterns (if enough data)
        if len(df["day_of_year"].unique()) > 30:
            # Find activity clusters throughout the year
            day_of_year_activity = df.groupby("day_of_year")["activity_count"].sum()
            peak_periods = day_of_year_activity.nlargest(5)

            temporal_insights["yearly_peaks"] = [
                {"day_of_year": int(day), "activity_level": int(activity)}
                for day, activity in peak_periods.items()
            ]

        # Week-over-week trends
        weekly_activity = df.groupby("week")["activity_count"].sum()
        if len(weekly_activity) > 4:
            temporal_insights["weekly_trends"] = {
                "most_active_week": int(weekly_activity.idxmax()),
                "weekly_consistency": (
                    round(1 - (weekly_activity.std() / weekly_activity.mean()), 2)
                    if weekly_activity.mean() > 0
                    else 0
                ),
            }

        # Day length correlation (entries throughout the day)
        daily_span = df.groupby("date")["hour"].apply(lambda x: x.max() - x.min())
        temporal_insights["daily_activity_span"] = {
            "average_active_hours_per_day": round(daily_span.mean(), 1),
            "longest_active_day_hours": int(daily_span.max()),
            "day_length_consistency": (
                round(1 - (daily_span.std() / daily_span.mean()), 2)
                if daily_span.mean() > 0
                else 0
            ),
        }

        return temporal_insights

    def _analyze_lifestyle_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze lifestyle patterns and work-life balance indicators."""
        lifestyle_patterns = {}

        # Work-life balance analysis
        work_entries = df[df["activity_types"].apply(lambda x: "work" in x)]
        personal_entries = df[df["activity_types"].apply(lambda x: "personal" in x)]
        social_entries = df[df["activity_types"].apply(lambda x: "social" in x)]

        total_entries = len(df)

        lifestyle_patterns["work_life_balance"] = {
            "work_percentage": (
                round((len(work_entries) / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
            "personal_percentage": (
                round((len(personal_entries) / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
            "social_percentage": (
                round((len(social_entries) / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
            "balance_score": self._calculate_balance_score(
                work_entries, personal_entries, social_entries, total_entries
            ),
        }

        # Health and wellness patterns
        health_entries = df[df["activity_types"].apply(lambda x: "health" in x)]
        lifestyle_patterns["wellness_focus"] = {
            "health_activity_percentage": (
                round((len(health_entries) / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
            "wellness_consistency": (
                len(health_entries["date"].unique()) / len(df["date"].unique())
                if len(df["date"].unique()) > 0
                else 0
            ),
        }

        # Creative and learning patterns
        creative_entries = df[df["activity_types"].apply(lambda x: "creative" in x)]
        learning_entries = df[df["activity_types"].apply(lambda x: "learning" in x)]

        lifestyle_patterns["growth_activities"] = {
            "creative_percentage": (
                round((len(creative_entries) / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
            "learning_percentage": (
                round((len(learning_entries) / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
            "growth_focus_score": (
                round(
                    (len(creative_entries) + len(learning_entries)) / total_entries, 2
                )
                if total_entries > 0
                else 0
            ),
        }

        return lifestyle_patterns

    def _calculate_balance_score(
        self, work_entries, personal_entries, social_entries, total_entries
    ) -> float:
        """Calculate a work-life balance score."""
        if total_entries == 0:
            return 0.0

        work_ratio = len(work_entries) / total_entries
        personal_ratio = len(personal_entries) / total_entries
        social_ratio = len(social_entries) / total_entries

        # Ideal ratios: work ~40%, personal ~40%, social ~20%
        ideal_work = 0.4
        ideal_personal = 0.4
        ideal_social = 0.2

        # Calculate deviation from ideal
        work_deviation = abs(work_ratio - ideal_work)
        personal_deviation = abs(personal_ratio - ideal_personal)
        social_deviation = abs(social_ratio - ideal_social)

        # Balance score (1.0 = perfect balance, 0.0 = completely unbalanced)
        balance_score = (
            1.0 - (work_deviation + personal_deviation + social_deviation) / 3
        )
        return round(max(balance_score, 0.0), 2)

    def _analyze_seasonal_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze seasonal patterns if enough data is available."""
        seasonal_patterns = {}

        # Only analyze if we have data spanning multiple months
        unique_months = df["month"].unique()
        if len(unique_months) < 3:
            return {"note": "Insufficient data for seasonal analysis"}

        # Map months to seasons
        season_map = {
            12: "winter",
            1: "winter",
            2: "winter",
            3: "spring",
            4: "spring",
            5: "spring",
            6: "summer",
            7: "summer",
            8: "summer",
            9: "fall",
            10: "fall",
            11: "fall",
        }

        df["season"] = df["month"].map(season_map)

        # Activity by season
        seasonal_activity = df.groupby("season")["activity_count"].mean()
        seasonal_patterns["activity_by_season"] = {
            season: round(avg_activity, 1)
            for season, avg_activity in seasonal_activity.items()
        }

        # Mood by season
        seasonal_mood = df.groupby("season")["primary_mood"].apply(
            lambda x: (x == "positive").mean() * 100
        )
        seasonal_patterns["mood_by_season"] = {
            season: round(mood_percentage, 1)
            for season, mood_percentage in seasonal_mood.items()
        }

        # Most and least active seasons
        seasonal_patterns["most_active_season"] = (
            seasonal_activity.idxmax() if not seasonal_activity.empty else None
        )
        seasonal_patterns["most_positive_season"] = (
            seasonal_mood.idxmax() if not seasonal_mood.empty else None
        )

        return seasonal_patterns

    def _generate_daily_insights_recommendations(self, df: pd.DataFrame) -> List[str]:
        """Generate personalized recommendations based on daily patterns."""
        recommendations = []

        # Analyze current patterns
        daily_activity = df.groupby("date")["activity_count"].sum()
        mood_distribution = df["primary_mood"].value_counts(normalize=True)
        energy_distribution = df["energy_level"].value_counts(normalize=True)

        # Activity level recommendations
        avg_daily_activity = daily_activity.mean()
        if avg_daily_activity < 3:
            recommendations.append(
                "Consider adding more varied activities to your daily routine to increase engagement and fulfillment"
            )
        elif avg_daily_activity > 15:
            recommendations.append(
                "You have very active days! Make sure to schedule downtime and rest to avoid burnout"
            )

        # Mood recommendations
        positive_mood_rate = mood_distribution.get("positive", 0)
        if positive_mood_rate < 0.4:
            recommendations.append(
                "Focus on activities that bring you joy and consider incorporating mood-boosting practices into your routine"
            )

        # Energy recommendations
        low_energy_rate = energy_distribution.get("low", 0)
        if low_energy_rate > 0.4:
            recommendations.append(
                "Consider evaluating your sleep schedule, nutrition, and stress levels to improve your energy levels"
            )

        # Weekend vs weekday balance
        weekend_days = ["Saturday", "Sunday"]
        weekday_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

        weekend_data = df[df["weekday"].isin(weekend_days)]
        weekday_data = df[df["weekday"].isin(weekday_days)]

        if not weekend_data.empty and not weekday_data.empty:
            weekend_mood_positive = (weekend_data["primary_mood"] == "positive").mean()
            weekday_mood_positive = (weekday_data["primary_mood"] == "positive").mean()

            if weekday_mood_positive < weekend_mood_positive - 0.2:
                recommendations.append(
                    "Your weekday mood is significantly lower than weekends. Consider ways to bring more joy into your work week"
                )

        # Activity diversity
        all_activity_types = []
        for types_list in df["activity_types"]:
            all_activity_types.extend(types_list)

        unique_activities = len(set(all_activity_types))
        total_activity_mentions = len(all_activity_types)

        if unique_activities < total_activity_mentions / 10:  # Low diversity
            recommendations.append(
                "Try diversifying your activities to include more variety in work, social, creative, and wellness pursuits"
            )

        # Consistency recommendations
        activity_cv = (
            daily_activity.std() / daily_activity.mean()
            if daily_activity.mean() > 0
            else float("inf")
        )
        if activity_cv > 0.8:
            recommendations.append(
                "Your daily activity levels vary significantly. Consider establishing more consistent daily routines"
            )

        return recommendations[:5]  # Return top 5 recommendations
