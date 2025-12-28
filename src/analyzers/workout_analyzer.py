"""
Workout Pattern Analyzer for Digital Life Wrapped
Analyzes fitness and workout patterns from text entries
"""

import re
from typing import Dict, List, Any
from collections import defaultdict, Counter
import pandas as pd
import numpy as np


class WorkoutAnalyzer:
    """
    Analyzes workout and fitness patterns from standardized text entries.
    """

    def __init__(self):
        # Exercise type categorization
        self.exercise_types = {
            "cardio": {
                "run",
                "running",
                "jog",
                "jogging",
                "walk",
                "walking",
                "bike",
                "cycling",
                "swim",
                "swimming",
                "elliptical",
                "treadmill",
                "cardio",
                "hiit",
                "marathon",
                "half marathon",
                "5k",
                "10k",
                "sprint",
                "interval",
            },
            "strength": {
                "lift",
                "lifting",
                "weights",
                "gym",
                "bench",
                "press",
                "squat",
                "deadlift",
                "curl",
                "row",
                "pullup",
                "pushup",
                "pushups",
                "pullups",
                "strength",
                "resistance",
                "barbell",
                "dumbbell",
                "machine",
            },
            "flexibility": {
                "yoga",
                "pilates",
                "stretch",
                "stretching",
                "flexibility",
                "meditation",
                "mindfulness",
                "balance",
                "core",
            },
            "sports": {
                "basketball",
                "soccer",
                "football",
                "tennis",
                "golf",
                "volleyball",
                "baseball",
                "hockey",
                "boxing",
                "martial arts",
                "climbing",
                "hiking",
            },
            "crossfit": {
                "crossfit",
                "wod",
                "workout of the day",
                "amrap",
                "emom",
                "metcon",
                "conditioning",
                "functional",
            },
        }

        # Workout metrics patterns
        self.metric_patterns = {
            "distance": [
                r"(\d+(?:\.\d+)?)\s*(?:mile|miles|mi|m|km|kilometer|kilometers)",
                r"ran\s+(\d+(?:\.\d+)?)",
                r"(\d+(?:\.\d+)?)\s*k\b",  # 5k, 10k, etc.
            ],
            "weight": [
                r"(\d+(?:\.\d+)?)\s*(?:lb|lbs|pound|pounds|kg|kilogram|kilograms)",
                r"lifted\s+(\d+(?:\.\d+)?)",
                r"bench\s+(\d+(?:\.\d+)?)",
                r"squat\s+(\d+(?:\.\d+)?)",
                r"deadlift\s+(\d+(?:\.\d+)?)",
            ],
            "time": [
                r"(\d+)\s*(?:min|mins|minute|minutes)",
                r"(\d+)\s*(?:hr|hrs|hour|hours)",
                r"(\d{1,2}):(\d{2})\s*(?:hr|hour|time)",  # 1:30 format
                r"(\d+)\s*(?:sec|seconds)",
            ],
            "reps": [
                r"(\d+)\s*(?:rep|reps|repetition|repetitions)",
                r"x\s*(\d+)",  # 3x10 format
                r"(\d+)\s*(?:set|sets)",
            ],
            "heart_rate": [
                r"(\d+)\s*(?:bpm|beats per minute|hr|heart rate)",
                r"heart rate\s*:?\s*(\d+)",
            ],
        }

        # Workout quality indicators
        self.quality_indicators = {
            "positive": {
                "great",
                "awesome",
                "amazing",
                "strong",
                "powerful",
                "intense",
                "good",
                "solid",
                "effective",
                "productive",
                "successful",
                "pr",
                "personal record",
                "pb",
                "personal best",
                "improved",
                "progress",
                "gains",
                "breakthrough",
                "accomplished",
            },
            "negative": {
                "tired",
                "exhausted",
                "weak",
                "struggled",
                "difficult",
                "hard",
                "failed",
                "couldn't",
                "missed",
                "skipped",
                "injured",
                "sore",
                "pain",
                "hurt",
                "disappointing",
                "frustrating",
            },
            "neutral": {
                "okay",
                "fine",
                "normal",
                "standard",
                "regular",
                "routine",
                "maintenance",
                "recovery",
                "light",
                "easy",
            },
        }

        # Body parts and muscle groups
        self.body_parts = {
            "upper": {
                "chest",
                "back",
                "shoulders",
                "arms",
                "biceps",
                "triceps",
                "lats",
                "delts",
                "pecs",
                "traps",
                "forearms",
                "upper body",
            },
            "lower": {
                "legs",
                "quads",
                "hamstrings",
                "glutes",
                "calves",
                "thighs",
                "hips",
                "lower body",
                "leg day",
            },
            "core": {"abs", "core", "abdominals", "obliques", "stomach"},
        }

    def analyze_workouts(self, entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze workout patterns from standardized entries.

        Args:
            entries: List of standardized entries containing workout data

        Returns:
            Comprehensive workout analysis results
        """
        if not entries:
            return {"error": "No workout data provided"}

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

        # Extract workout information from each entry
        df = self._extract_workout_info(df)

        # Filter to workout entries only
        workout_df = df[df["is_workout"]].copy()

        if len(workout_df) == 0:
            return {"error": "No workout entries detected"}

        insights = {
            "total_workouts": len(workout_df),
            "workout_frequency": self._analyze_frequency(workout_df),
            "exercise_patterns": self._analyze_exercise_patterns(workout_df),
            "performance_trends": self._analyze_performance_trends(workout_df),
            "workout_quality": self._analyze_workout_quality(workout_df),
            "body_focus": self._analyze_body_focus(workout_df),
            "temporal_patterns": self._analyze_temporal_patterns(workout_df),
            "metrics_analysis": self._analyze_metrics(workout_df),
            "consistency_insights": self._analyze_consistency(workout_df),
            "top_achievements": self._identify_achievements(workout_df),
            "recommendations": self._generate_recommendations(workout_df),
        }

        return insights

    def _extract_workout_info(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract workout information from text entries."""
        df["is_workout"] = False
        df["exercise_types"] = ""
        df["workout_quality"] = "neutral"
        df["body_parts"] = ""
        df["metrics"] = {}
        df["workout_intensity"] = 0.0

        for idx, row in df.iterrows():
            text = str(row["text"]).lower()

            # Check if this is a workout entry
            workout_score = self._calculate_workout_score(text)
            if workout_score >= 0.3:
                df.at[idx, "is_workout"] = True

                # Extract exercise types
                exercise_types = self._extract_exercise_types(text)
                df.at[idx, "exercise_types"] = ", ".join(exercise_types)

                # Extract workout quality
                quality = self._extract_workout_quality(text)
                df.at[idx, "workout_quality"] = quality

                # Extract body parts
                body_parts = self._extract_body_parts(text)
                df.at[idx, "body_parts"] = ", ".join(body_parts)

                # Extract metrics
                metrics = self._extract_metrics(
                    row["text"]
                )  # Use original case for numbers
                df.at[idx, "metrics"] = metrics

                # Calculate intensity score
                intensity = self._calculate_intensity(text, metrics)
                df.at[idx, "workout_intensity"] = intensity

        return df

    def _calculate_workout_score(self, text: str) -> float:
        """Calculate likelihood that text describes a workout."""
        score = 0.0
        words = set(text.split())

        # Check for exercise keywords
        for exercise_type, keywords in self.exercise_types.items():
            matches = len(words.intersection(keywords))
            score += matches * 0.2

        # Check for metric patterns
        for metric_type, patterns in self.metric_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    score += 0.15

        # Check for quality indicators (suggests reflection on workout)
        for quality_type, indicators in self.quality_indicators.items():
            matches = len(words.intersection(indicators))
            score += matches * 0.1

        return min(score, 1.0)

    def _extract_exercise_types(self, text: str) -> List[str]:
        """Extract exercise types from text."""
        words = set(text.split())
        found_types = []

        for exercise_type, keywords in self.exercise_types.items():
            if words.intersection(keywords):
                found_types.append(exercise_type)

        return found_types

    def _extract_workout_quality(self, text: str) -> str:
        """Extract workout quality sentiment."""
        words = set(text.split())

        positive_score = len(words.intersection(self.quality_indicators["positive"]))
        negative_score = len(words.intersection(self.quality_indicators["negative"]))

        if positive_score > negative_score:
            return "positive"
        elif negative_score > positive_score:
            return "negative"
        else:
            return "neutral"

    def _extract_body_parts(self, text: str) -> List[str]:
        """Extract targeted body parts from workout description."""
        words = set(text.split())
        found_parts = []

        for body_group, parts in self.body_parts.items():
            if words.intersection(parts):
                found_parts.append(body_group)

        return found_parts

    def _extract_metrics(self, text: str) -> Dict[str, List[float]]:
        """Extract numerical metrics from workout text."""
        metrics = defaultdict(list)

        for metric_type, patterns in self.metric_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        # Handle time format like (1, 30) for 1:30
                        if metric_type == "time" and len(match) == 2:
                            value = (
                                float(match[0]) + float(match[1]) / 60
                            )  # Convert to decimal hours
                        else:
                            value = float(match[0])
                    else:
                        value = float(match)
                    metrics[metric_type].append(value)

        return dict(metrics)

    def _calculate_intensity(self, text: str, metrics: Dict[str, List[float]]) -> float:
        """Calculate workout intensity based on text and metrics."""
        intensity = 0.0

        # Intensity keywords
        high_intensity_words = {
            "intense",
            "hard",
            "heavy",
            "max",
            "personal record",
            "pr",
            "hiit",
        }
        medium_intensity_words = {"moderate", "good", "solid", "decent"}
        low_intensity_words = {"easy", "light", "recovery", "gentle"}

        words = set(text.split())

        if words.intersection(high_intensity_words):
            intensity += 0.8
        elif words.intersection(medium_intensity_words):
            intensity += 0.5
        elif words.intersection(low_intensity_words):
            intensity += 0.2

        # Adjust based on metrics
        if metrics:
            # High weights suggest strength training
            if "weight" in metrics and max(metrics["weight"]) > 100:
                intensity += 0.3
            # Long distances suggest endurance
            if "distance" in metrics and max(metrics["distance"]) > 5:
                intensity += 0.2
            # High rep counts suggest conditioning
            if "reps" in metrics and max(metrics["reps"]) > 20:
                intensity += 0.2

        return min(intensity, 1.0)

    def _analyze_frequency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze workout frequency patterns."""
        if "timestamp" not in df.columns or df["timestamp"].isna().all():
            return {"error": "No timestamp data available"}

        df_with_dates = df[df["timestamp"].notna()].copy()
        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])
        df_with_dates["date"] = df_with_dates["timestamp"].dt.date

        # Daily frequency
        daily_workouts = df_with_dates.groupby("date").size()

        # Weekly frequency
        df_with_dates["week"] = df_with_dates["timestamp"].dt.isocalendar().week
        weekly_workouts = df_with_dates.groupby("week").size()

        # Monthly frequency
        df_with_dates["month"] = df_with_dates["timestamp"].dt.to_period("M")
        # monthly_workouts = df_with_dates.groupby("month").size()

        frequency_analysis = {
            "workouts_per_week": {
                "average": round(weekly_workouts.mean(), 1),
                "max": int(weekly_workouts.max()),
                "min": int(weekly_workouts.min()),
            },
            "most_active_week": {
                "week": int(weekly_workouts.idxmax()),
                "workout_count": int(weekly_workouts.max()),
            },
            "consistency_score": (
                round(1 - (weekly_workouts.std() / weekly_workouts.mean()), 2)
                if weekly_workouts.mean() > 0
                else 0
            ),
            "total_active_days": len(daily_workouts),
            "longest_streak": self._calculate_longest_streak(daily_workouts.index),
        }

        return frequency_analysis

    def _calculate_longest_streak(self, workout_dates) -> int:
        """Calculate longest consecutive workout streak."""
        if not workout_dates:
            return 0

        workout_dates = sorted(workout_dates)
        current_streak = 1
        longest_streak = 1

        for i in range(1, len(workout_dates)):
            if (workout_dates[i] - workout_dates[i - 1]).days == 1:
                current_streak += 1
                longest_streak = max(longest_streak, current_streak)
            else:
                current_streak = 1

        return longest_streak

    def _analyze_exercise_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze patterns in exercise types and preferences."""
        exercise_data = []
        for _, row in df.iterrows():
            if row["exercise_types"]:
                types = [t.strip() for t in row["exercise_types"].split(",")]
                exercise_data.extend(types)

        if not exercise_data:
            return {"error": "No exercise type data found"}

        type_counts = Counter(exercise_data)
        total_workouts = len(df)

        patterns = {
            "preferred_exercises": [
                {
                    "type": exercise_type,
                    "count": count,
                    "percentage": round((count / total_workouts) * 100, 1),
                }
                for exercise_type, count in type_counts.most_common(5)
            ],
            "exercise_diversity": {
                "unique_types": len(type_counts),
                "diversity_score": (
                    round(len(type_counts) / total_workouts, 2)
                    if total_workouts > 0
                    else 0
                ),
            },
        }

        return patterns

    def _analyze_performance_trends(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze performance trends over time."""
        trends = {}

        if "timestamp" in df.columns:
            df_with_dates = df[df["timestamp"].notna()].copy()
            df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])

            # Analyze intensity trends
            if "workout_intensity" in df_with_dates.columns:
                df_with_dates = df_with_dates.sort_values("timestamp")
                intensity_trend = self._calculate_trend(
                    df_with_dates["workout_intensity"].values
                )

                trends["intensity_trend"] = {
                    "direction": (
                        "improving"
                        if intensity_trend > 0.1
                        else "declining" if intensity_trend < -0.1 else "stable"
                    ),
                    "average_intensity": round(
                        df_with_dates["workout_intensity"].mean(), 2
                    ),
                    "peak_intensity": round(
                        df_with_dates["workout_intensity"].max(), 2
                    ),
                }

            # Quality trends
            quality_scores = []
            for _, row in df_with_dates.iterrows():
                if row["workout_quality"] == "positive":
                    quality_scores.append(1)
                elif row["workout_quality"] == "negative":
                    quality_scores.append(-1)
                else:
                    quality_scores.append(0)

            if quality_scores:
                avg_quality = np.mean(quality_scores)
                trends["quality_trend"] = {
                    "average_quality_score": round(avg_quality, 2),
                    "positive_workout_percentage": round(
                        (quality_scores.count(1) / len(quality_scores)) * 100, 1
                    ),
                    "improving": avg_quality > 0,
                }

        return trends

    def _calculate_trend(self, values: np.ndarray) -> float:
        """Calculate trend direction using linear regression slope."""
        if len(values) < 2:
            return 0.0

        x = np.arange(len(values))
        slope = np.polyfit(x, values, 1)[0]
        return slope

    def _analyze_workout_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze overall workout quality patterns."""
        quality_counts = df["workout_quality"].value_counts()
        total = len(df)

        quality_analysis = {
            "quality_distribution": {
                quality: {
                    "count": int(count),
                    "percentage": round((count / total) * 100, 1),
                }
                for quality, count in quality_counts.items()
            },
            "dominant_quality": (
                quality_counts.index[0] if len(quality_counts) > 0 else "unknown"
            ),
            "satisfaction_score": (
                round(
                    (
                        quality_counts.get("positive", 0)
                        - quality_counts.get("negative", 0)
                    )
                    / total,
                    2,
                )
                if total > 0
                else 0
            ),
        }

        return quality_analysis

    def _analyze_body_focus(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze which body parts are most frequently targeted."""
        body_data = []
        for _, row in df.iterrows():
            if row["body_parts"]:
                parts = [p.strip() for p in row["body_parts"].split(",")]
                body_data.extend(parts)

        if not body_data:
            return {"error": "No body part data found"}

        part_counts = Counter(body_data)
        total_targeted = len(body_data)

        focus_analysis = {
            "most_targeted": [
                {
                    "body_part": part,
                    "count": count,
                    "percentage": round((count / total_targeted) * 100, 1),
                }
                for part, count in part_counts.most_common(5)
            ],
            "balance_score": (
                round(1 - (max(part_counts.values()) / total_targeted), 2)
                if total_targeted > 0
                else 0
            ),
            "primary_focus": (
                part_counts.most_common(1)[0][0] if part_counts else "unknown"
            ),
        }

        return focus_analysis

    def _analyze_temporal_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze when workouts typically occur."""
        if "timestamp" not in df.columns or df["timestamp"].isna().all():
            return {"error": "No timestamp data available"}

        df_with_dates = df[df["timestamp"].notna()].copy()
        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])

        # Hour analysis
        df_with_dates["hour"] = df_with_dates["timestamp"].dt.hour
        hourly_counts = df_with_dates["hour"].value_counts()

        # Day of week analysis
        df_with_dates["weekday"] = df_with_dates["timestamp"].dt.day_name()
        weekday_counts = df_with_dates["weekday"].value_counts()

        temporal_patterns = {
            "preferred_workout_time": {
                "peak_hour": int(hourly_counts.index[0]),
                "time_period": self._get_time_period(hourly_counts.index[0]),
            },
            "favorite_workout_days": [
                {"day": day, "count": int(count)}
                for day, count in weekday_counts.head(3).items()
            ],
            "workout_schedule_consistency": (
                round(1 - (hourly_counts.std() / hourly_counts.mean()), 2)
                if hourly_counts.mean() > 0
                else 0
            ),
        }

        return temporal_patterns

    def _get_time_period(self, hour: int) -> str:
        """Convert hour to time period name."""
        if 5 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        else:
            return "night"

    def _analyze_metrics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze workout metrics and measurements."""
        all_metrics = defaultdict(list)

        for _, row in df.iterrows():
            metrics = row.get("metrics", {})
            for metric_type, values in metrics.items():
                all_metrics[metric_type].extend(values)

        if not all_metrics:
            return {"error": "No metrics data found"}

        metrics_analysis = {}

        for metric_type, values in all_metrics.items():
            if values:
                metrics_analysis[metric_type] = {
                    "total_records": len(values),
                    "average": round(np.mean(values), 2),
                    "max": round(max(values), 2),
                    "min": round(min(values), 2),
                    "improvement": self._calculate_metric_improvement(values),
                }

        return metrics_analysis

    def _calculate_metric_improvement(self, values: List[float]) -> Dict[str, Any]:
        """Calculate improvement in a metric over time."""
        if len(values) < 2:
            return {"improvement_percentage": 0, "trend": "insufficient_data"}

        # Simple improvement: compare first half to second half
        mid_point = len(values) // 2
        first_half_avg = np.mean(values[:mid_point])
        second_half_avg = np.mean(values[mid_point:])

        if first_half_avg > 0:
            improvement_pct = (
                (second_half_avg - first_half_avg) / first_half_avg
            ) * 100
        else:
            improvement_pct = 0

        return {
            "improvement_percentage": round(improvement_pct, 1),
            "trend": (
                "improving"
                if improvement_pct > 5
                else "declining" if improvement_pct < -5 else "stable"
            ),
        }

    def _analyze_consistency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze workout consistency and patterns."""
        if "timestamp" not in df.columns:
            return {"error": "No timestamp data available"}

        df_with_dates = df[df["timestamp"].notna()].copy()
        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])
        df_with_dates["date"] = df_with_dates["timestamp"].dt.date

        dates = sorted(df_with_dates["date"].unique())

        if len(dates) < 2:
            return {"error": "Insufficient data for consistency analysis"}

        # Calculate gaps between workouts
        gaps = []
        for i in range(1, len(dates)):
            gap = (dates[i] - dates[i - 1]).days - 1  # Days between workouts
            gaps.append(gap)

        consistency = {
            "average_rest_days": round(np.mean(gaps), 1) if gaps else 0,
            "longest_break": max(gaps) if gaps else 0,
            "consistency_rating": self._calculate_consistency_rating(gaps),
        }

        return consistency

    def _calculate_consistency_rating(self, gaps: List[int]) -> str:
        """Calculate consistency rating based on gaps between workouts."""
        if not gaps:
            return "unknown"

        avg_gap = np.mean(gaps)
        gap_std = np.std(gaps)

        if avg_gap <= 1 and gap_std <= 1:
            return "excellent"
        elif avg_gap <= 2 and gap_std <= 2:
            return "good"
        elif avg_gap <= 3 and gap_std <= 3:
            return "fair"
        else:
            return "inconsistent"

    def _identify_achievements(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Identify notable achievements and milestones."""
        achievements = []

        # Check for personal records mentioned in text
        for _, row in df.iterrows():
            text = str(row["text"]).lower()
            if any(
                term in text
                for term in ["pr", "personal record", "pb", "personal best"]
            ):
                achievements.append(
                    {
                        "type": "personal_record",
                        "description": row["text"][:100]
                        + ("..." if len(row["text"]) > 100 else ""),
                        "date": row.get("timestamp", "unknown"),
                    }
                )

        # Check for high intensity workouts
        high_intensity = df[df["workout_intensity"] >= 0.8]
        if not high_intensity.empty:
            peak_workout = high_intensity.loc[
                high_intensity["workout_intensity"].idxmax()
            ]
            achievements.append(
                {
                    "type": "peak_intensity",
                    "description": f"Most intense workout (intensity: {peak_workout['workout_intensity']:.2f})",
                    "date": peak_workout.get("timestamp", "unknown"),
                    "details": peak_workout["text"][:100]
                    + ("..." if len(peak_workout["text"]) > 100 else ""),
                }
            )

        return achievements[:5]  # Return top 5 achievements

    def _generate_recommendations(self, df: pd.DataFrame) -> List[str]:
        """Generate personalized workout recommendations."""
        recommendations = []

        # Analyze workout balance
        exercise_types = []
        for _, row in df.iterrows():
            if row["exercise_types"]:
                types = [t.strip() for t in row["exercise_types"].split(",")]
                exercise_types.extend(types)

        type_counts = Counter(exercise_types)

        # Recommend balance if needed
        if "cardio" in type_counts and "strength" not in type_counts:
            recommendations.append(
                "Consider adding strength training to complement your cardio routine"
            )
        elif "strength" in type_counts and "cardio" not in type_counts:
            recommendations.append(
                "Consider adding cardio exercises for cardiovascular health"
            )

        if "flexibility" not in type_counts:
            recommendations.append(
                "Try incorporating yoga or stretching for better flexibility and recovery"
            )

        # Frequency recommendations
        total_workouts = len(df)
        if "timestamp" in df.columns:
            df_with_dates = df[df["timestamp"].notna()]
            if not df_with_dates.empty:
                timespan_days = (
                    df_with_dates["timestamp"].max() - df_with_dates["timestamp"].min()
                ).days
                if timespan_days > 0:
                    workouts_per_week = (total_workouts / timespan_days) * 7
                    if workouts_per_week < 3:
                        recommendations.append(
                            "Try to increase workout frequency to 3-4 times per week for optimal results"
                        )

        # Quality recommendations
        quality_counts = df["workout_quality"].value_counts()
        negative_percentage = (quality_counts.get("negative", 0) / total_workouts) * 100
        if negative_percentage > 30:
            recommendations.append(
                "Focus on recovery and proper form to improve workout satisfaction"
            )

        return recommendations[:3]  # Return top 3 recommendations
