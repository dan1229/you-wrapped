"""
Journal Entry Analyzer for Digital Life Wrapped
Analyzes personal journal entries for emotional patterns, reflection insights, and personal growth
"""

import re
from typing import Dict, List, Any, Tuple
from collections import defaultdict, Counter
import pandas as pd
import numpy as np
from textblob import TextBlob


class JournalAnalyzer:
    """
    Analyzes journal entries for emotional patterns, personal growth, and reflection insights.
    """

    def __init__(self):
        # Emotion categories with expanded vocabulary
        self.emotions = {
            "positive": {
                "joy": {
                    "happy",
                    "joyful",
                    "elated",
                    "cheerful",
                    "delighted",
                    "ecstatic",
                    "overjoyed",
                },
                "gratitude": {
                    "grateful",
                    "thankful",
                    "appreciative",
                    "blessed",
                    "fortunate",
                },
                "love": {"love", "adore", "cherish", "affection", "caring", "warm"},
                "excitement": {
                    "excited",
                    "thrilled",
                    "energized",
                    "enthusiastic",
                    "pumped",
                    "stoked",
                },
                "peace": {
                    "peaceful",
                    "calm",
                    "serene",
                    "tranquil",
                    "relaxed",
                    "content",
                },
                "confidence": {
                    "confident",
                    "proud",
                    "accomplished",
                    "successful",
                    "capable",
                    "strong",
                },
                "hope": {
                    "hopeful",
                    "optimistic",
                    "positive",
                    "encouraging",
                    "inspired",
                    "motivated",
                },
            },
            "negative": {
                "sadness": {
                    "sad",
                    "depressed",
                    "melancholy",
                    "sorrowful",
                    "gloomy",
                    "down",
                    "blue",
                },
                "anger": {
                    "angry",
                    "furious",
                    "irritated",
                    "annoyed",
                    "frustrated",
                    "mad",
                    "rage",
                },
                "anxiety": {
                    "anxious",
                    "worried",
                    "nervous",
                    "stressed",
                    "tense",
                    "overwhelmed",
                    "panic",
                },
                "fear": {
                    "afraid",
                    "scared",
                    "fearful",
                    "terrified",
                    "anxious",
                    "worried",
                },
                "loneliness": {
                    "lonely",
                    "isolated",
                    "alone",
                    "disconnected",
                    "abandoned",
                },
                "regret": {
                    "regretful",
                    "guilty",
                    "ashamed",
                    "disappointed",
                    "remorseful",
                },
                "exhaustion": {
                    "tired",
                    "exhausted",
                    "drained",
                    "weary",
                    "burnt out",
                    "fatigued",
                },
            },
            "neutral": {
                "contemplative": {
                    "thoughtful",
                    "reflective",
                    "pensive",
                    "contemplative",
                    "introspective",
                },
                "curious": {
                    "curious",
                    "wondering",
                    "questioning",
                    "interested",
                    "intrigued",
                },
                "calm": {"okay", "fine", "normal", "stable", "neutral", "balanced"},
            },
        }

        # Life themes and topics
        self.life_themes = {
            "relationships": {
                "family",
                "friends",
                "partner",
                "boyfriend",
                "girlfriend",
                "spouse",
                "marriage",
                "relationship",
                "social",
                "connection",
                "bonding",
                "love",
                "dating",
            },
            "work_career": {
                "work",
                "job",
                "career",
                "office",
                "meeting",
                "project",
                "deadline",
                "boss",
                "colleague",
                "promotion",
                "interview",
                "salary",
                "professional",
            },
            "health_wellness": {
                "health",
                "doctor",
                "exercise",
                "diet",
                "sleep",
                "wellness",
                "fitness",
                "medical",
                "therapy",
                "meditation",
                "mindfulness",
                "self-care",
            },
            "personal_growth": {
                "learning",
                "growth",
                "development",
                "goals",
                "achievement",
                "progress",
                "skill",
                "improvement",
                "challenge",
                "overcome",
                "lesson",
                "insight",
            },
            "creativity": {
                "creative",
                "art",
                "music",
                "writing",
                "painting",
                "design",
                "expression",
                "imagination",
                "inspiration",
                "artistic",
                "craft",
                "hobby",
            },
            "travel_adventure": {
                "travel",
                "trip",
                "vacation",
                "adventure",
                "explore",
                "journey",
                "destination",
                "flight",
                "hotel",
                "sightseeing",
                "culture",
            },
            "spirituality": {
                "spiritual",
                "faith",
                "prayer",
                "meditation",
                "belief",
                "purpose",
                "meaning",
                "soul",
                "divine",
                "religion",
                "philosophy",
            },
            "finance": {
                "money",
                "financial",
                "budget",
                "savings",
                "investment",
                "expense",
                "income",
                "debt",
                "purchase",
                "economy",
                "cost",
            },
        }

        # Personal growth indicators
        self.growth_patterns = {
            "learning": [
                r"learned\s+(?:that|how|about|to)\s+(.+)",
                r"discovered\s+(?:that|how)?\s*(.+)",
                r"realized\s+(?:that)?\s*(.+)",
                r"understood\s+(?:that|how)?\s*(.+)",
                r"figured\s+out\s+(.+)",
            ],
            "goals": [
                r"goal\s+(?:is|was|of)\s+(.+)",
                r"want\s+to\s+(.+)",
                r"plan\s+to\s+(.+)",
                r"hope\s+to\s+(.+)",
                r"aim\s+to\s+(.+)",
                r"working\s+(?:on|towards)\s+(.+)",
            ],
            "challenges": [
                r"struggling\s+(?:with|to)\s+(.+)",
                r"difficult\s+(?:to|for)\s+(.+)",
                r"challenge\s+(?:is|was|of)\s+(.+)",
                r"problem\s+(?:with|is)\s+(.+)",
                r"hard\s+to\s+(.+)",
            ],
            "achievements": [
                r"accomplished\s+(.+)",
                r"achieved\s+(.+)",
                r"succeeded\s+(?:in|at)\s+(.+)",
                r"completed\s+(.+)",
                r"finished\s+(.+)",
                r"proud\s+(?:of|that)\s+(.+)",
            ],
        }

        # Reflection quality indicators
        self.reflection_indicators = {
            "deep": {
                "reflect",
                "reflection",
                "introspection",
                "contemplation",
                "ponder",
                "consider",
                "analyze",
                "examine",
                "evaluate",
                "assess",
            },
            "gratitude": {
                "grateful",
                "thankful",
                "appreciate",
                "blessed",
                "fortunate",
                "lucky",
                "value",
                "treasure",
                "cherish",
            },
            "self_awareness": {
                "realize",
                "understand",
                "recognize",
                "acknowledge",
                "aware",
                "conscious",
                "notice",
                "observe",
                "insight",
                "epiphany",
            },
            "future_focused": {
                "plan",
                "goal",
                "future",
                "tomorrow",
                "next",
                "upcoming",
                "hope",
                "dream",
                "aspire",
                "envision",
                "anticipate",
            },
        }

    def analyze_journal_entries(self, entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze journal entries for emotional patterns and personal insights.

        Args:
            entries: List of standardized entries containing journal data

        Returns:
            Comprehensive journal analysis results
        """
        if not entries:
            return {"error": "No journal data provided"}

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

        # Extract journal information from each entry
        df = self._extract_journal_info(df)

        # Filter to journal entries only
        journal_df = df[df["is_journal"]].copy()

        if len(journal_df) == 0:
            return {"error": "No journal entries detected"}

        insights = {
            "total_entries": len(journal_df),
            "emotional_journey": self._analyze_emotional_journey(journal_df),
            "life_themes": self._analyze_life_themes(journal_df),
            "personal_growth": self._analyze_personal_growth(journal_df),
            "reflection_quality": self._analyze_reflection_quality(journal_df),
            "temporal_patterns": self._analyze_temporal_patterns(journal_df),
            "mood_correlations": self._analyze_mood_correlations(journal_df),
            "writing_patterns": self._analyze_writing_patterns(journal_df),
            "key_insights": self._extract_key_insights(journal_df),
            "emotional_milestones": self._identify_emotional_milestones(journal_df),
            "growth_trajectory": self._analyze_growth_trajectory(journal_df),
        }

        return insights

    def _extract_journal_info(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract journal-specific information from text entries."""
        df["is_journal"] = False
        df["primary_emotion"] = "neutral"
        df["emotion_intensity"] = 0.0
        df["sentiment_score"] = 0.0
        df["life_themes"] = ""
        df["growth_indicators"] = ""
        df["reflection_depth"] = 0.0
        df["word_count"] = 0

        for idx, row in df.iterrows():
            text = str(row["text"])
            text_lower = text.lower()

            # Check if this is a journal entry
            journal_score = self._calculate_journal_score(text_lower)
            if journal_score >= 0.25:
                df.at[idx, "is_journal"] = True

                # Extract emotional information
                emotion, intensity = self._extract_primary_emotion(text_lower)
                df.at[idx, "primary_emotion"] = emotion
                df.at[idx, "emotion_intensity"] = intensity

                # Calculate sentiment
                sentiment = self._calculate_sentiment(text)
                df.at[idx, "sentiment_score"] = sentiment

                # Extract life themes
                themes = self._extract_life_themes(text_lower)
                df.at[idx, "life_themes"] = ", ".join(themes)

                # Extract growth indicators
                growth = self._extract_growth_indicators(text)
                df.at[idx, "growth_indicators"] = ", ".join(growth)

                # Calculate reflection depth
                depth = self._calculate_reflection_depth(text_lower)
                df.at[idx, "reflection_depth"] = depth

                # Word count
                df.at[idx, "word_count"] = len(text.split())

        return df

    def _calculate_journal_score(self, text: str) -> float:
        """Calculate likelihood that text is a journal entry."""
        score = 0.0
        words = set(text.split())

        # Personal pronouns (strong indicator of journaling)
        personal_pronouns = {"i", "me", "my", "myself", "mine"}
        pronoun_count = len(
            [word for word in text.split() if word in personal_pronouns]
        )
        score += min(pronoun_count / len(text.split()), 0.3) if text.split() else 0

        # Emotional expression
        all_emotions = set()
        for emotion_type in self.emotions.values():
            for emotion_subtype in emotion_type.values():
                all_emotions.update(emotion_subtype)

        emotion_matches = len(words.intersection(all_emotions))
        score += emotion_matches * 0.1

        # Reflection indicators
        all_reflection = set()
        for reflection_type in self.reflection_indicators.values():
            all_reflection.update(reflection_type)

        reflection_matches = len(words.intersection(all_reflection))
        score += reflection_matches * 0.15

        # Temporal references (today, yesterday, etc.)
        temporal_words = {
            "today",
            "yesterday",
            "tonight",
            "this morning",
            "this evening",
            "earlier",
        }
        temporal_matches = len(words.intersection(temporal_words))
        score += temporal_matches * 0.1

        return min(score, 1.0)

    def _extract_primary_emotion(self, text: str) -> Tuple[str, float]:
        """Extract the primary emotion and its intensity from text."""
        words = set(text.split())
        emotion_scores = defaultdict(float)

        for emotion_category, emotion_types in self.emotions.items():
            for emotion_type, emotion_words in emotion_types.items():
                matches = len(words.intersection(emotion_words))
                if matches > 0:
                    emotion_scores[emotion_type] += matches

        if not emotion_scores:
            return "neutral", 0.0

        primary_emotion = max(emotion_scores, key=emotion_scores.get)
        intensity = (
            min(emotion_scores[primary_emotion] / len(text.split()), 1.0)
            if text.split()
            else 0
        )

        return primary_emotion, intensity

    def _calculate_sentiment(self, text: str) -> float:
        """Calculate sentiment score using TextBlob."""
        try:
            blob = TextBlob(text)
            return blob.sentiment.polarity
        except Exception as e:
            print(f"EXP: {e}")
            return 0.0

    def _extract_life_themes(self, text: str) -> List[str]:
        """Extract life themes mentioned in the entry."""
        words = set(text.split())
        found_themes = []

        for theme, keywords in self.life_themes.items():
            if words.intersection(keywords):
                found_themes.append(theme)

        return found_themes

    def _extract_growth_indicators(self, text: str) -> List[str]:
        """Extract personal growth indicators from text."""
        found_indicators = []

        for indicator_type, patterns in self.growth_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    found_indicators.append(indicator_type)
                    break  # Only add each type once per entry

        return found_indicators

    def _calculate_reflection_depth(self, text: str) -> float:
        """Calculate the depth of reflection in the entry."""
        words = set(text.split())
        depth_score = 0.0

        for indicator_type, indicators in self.reflection_indicators.items():
            matches = len(words.intersection(indicators))
            depth_score += matches * 0.2

        # Adjust for entry length
        if text.split():
            depth_score = min(depth_score / len(text.split()) * 100, 1.0)

        return depth_score

    def _analyze_emotional_journey(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze the emotional journey over time."""
        emotional_journey = {
            "emotion_distribution": {},
            "intensity_trends": {},
            "sentiment_analysis": {},
            "emotional_volatility": 0.0,
        }

        # Emotion distribution
        emotion_counts = df["primary_emotion"].value_counts()
        total_entries = len(df)

        emotional_journey["emotion_distribution"] = {
            emotion: {
                "count": int(count),
                "percentage": round((count / total_entries) * 100, 1),
            }
            for emotion, count in emotion_counts.items()
        }

        emotional_journey["dominant_emotion"] = (
            emotion_counts.index[0] if len(emotion_counts) > 0 else "neutral"
        )

        # Sentiment analysis
        avg_sentiment = df["sentiment_score"].mean()
        positive_entries = len(df[df["sentiment_score"] > 0.1])
        negative_entries = len(df[df["sentiment_score"] < -0.1])

        emotional_journey["sentiment_analysis"] = {
            "average_sentiment": round(avg_sentiment, 3),
            "positive_percentage": round((positive_entries / total_entries) * 100, 1),
            "negative_percentage": round((negative_entries / total_entries) * 100, 1),
            "overall_mood": (
                "positive"
                if avg_sentiment > 0.1
                else "negative" if avg_sentiment < -0.1 else "neutral"
            ),
        }

        # Emotional volatility
        if len(df) > 1:
            sentiment_std = df["sentiment_score"].std()
            emotional_journey["emotional_volatility"] = round(sentiment_std, 3)

        # Time-based emotional trends
        if "timestamp" in df.columns:
            temporal_emotions = self._analyze_emotional_trends_over_time(df)
            emotional_journey.update(temporal_emotions)

        return emotional_journey

    def _analyze_emotional_trends_over_time(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze how emotions change over time."""
        df_with_dates = df[df["timestamp"].notna()].copy()

        if df_with_dates.empty:
            return {}

        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])
        df_with_dates = df_with_dates.sort_values("timestamp")

        # Monthly emotional trends
        df_with_dates["month"] = df_with_dates["timestamp"].dt.to_period("M")
        monthly_sentiment = df_with_dates.groupby("month")["sentiment_score"].mean()

        trends = {}
        if len(monthly_sentiment) >= 2:
            # Find most and least positive months
            best_month = monthly_sentiment.idxmax()
            worst_month = monthly_sentiment.idxmin()

            trends["monthly_patterns"] = {
                "most_positive_month": {
                    "month": str(best_month),
                    "average_sentiment": round(monthly_sentiment[best_month], 3),
                },
                "most_challenging_month": {
                    "month": str(worst_month),
                    "average_sentiment": round(monthly_sentiment[worst_month], 3),
                },
            }

            # Calculate emotional growth
            first_half = monthly_sentiment[: len(monthly_sentiment) // 2].mean()
            second_half = monthly_sentiment[len(monthly_sentiment) // 2 :].mean()

            trends["emotional_growth"] = {
                "trend": (
                    "improving"
                    if second_half > first_half + 0.1
                    else "declining" if second_half < first_half - 0.1 else "stable"
                ),
                "improvement_score": round(second_half - first_half, 3),
            }

        return trends

    def _analyze_life_themes(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze what life themes are most frequently discussed."""
        theme_data = []
        for _, row in df.iterrows():
            if row["life_themes"]:
                themes = [t.strip() for t in row["life_themes"].split(",")]
                theme_data.extend(themes)

        if not theme_data:
            return {"error": "No life themes detected"}

        theme_counts = Counter(theme_data)
        total_mentions = len(theme_data)

        life_themes_analysis = {
            "most_discussed_themes": [
                {
                    "theme": theme,
                    "count": count,
                    "percentage": round((count / total_mentions) * 100, 1),
                }
                for theme, count in theme_counts.most_common(5)
            ],
            "theme_diversity": {
                "unique_themes": len(theme_counts),
                "primary_focus": (
                    theme_counts.most_common(1)[0][0] if theme_counts else "unknown"
                ),
            },
        }

        # Analyze emotional patterns by theme
        if len(theme_counts) > 0:
            theme_emotions = self._analyze_theme_emotions(df, theme_counts)
            life_themes_analysis["theme_emotional_patterns"] = theme_emotions

        return life_themes_analysis

    def _analyze_theme_emotions(
        self, df: pd.DataFrame, theme_counts: Counter
    ) -> Dict[str, Any]:
        """Analyze emotional patterns associated with different life themes."""
        theme_emotions = {}

        for theme in theme_counts.most_common(3):  # Top 3 themes
            theme_name = theme[0]
            theme_entries = df[df["life_themes"].str.contains(theme_name, na=False)]

            if not theme_entries.empty:
                avg_sentiment = theme_entries["sentiment_score"].mean()
                primary_emotions = theme_entries["primary_emotion"].value_counts()

                theme_emotions[theme_name] = {
                    "average_sentiment": round(avg_sentiment, 3),
                    "emotional_tone": (
                        "positive"
                        if avg_sentiment > 0.1
                        else "negative" if avg_sentiment < -0.1 else "neutral"
                    ),
                    "common_emotions": primary_emotions.head(3).to_dict(),
                }

        return theme_emotions

    def _analyze_personal_growth(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze personal growth patterns and insights."""
        growth_data = []
        for _, row in df.iterrows():
            if row["growth_indicators"]:
                indicators = [i.strip() for i in row["growth_indicators"].split(",")]
                growth_data.extend(indicators)

        if not growth_data:
            return {"error": "No growth indicators detected"}

        growth_counts = Counter(growth_data)

        growth_analysis = {
            "growth_areas": [
                {
                    "area": area,
                    "count": count,
                    "percentage": round((count / len(growth_data)) * 100, 1),
                }
                for area, count in growth_counts.most_common()
            ],
            "primary_growth_focus": (
                growth_counts.most_common(1)[0][0] if growth_counts else "unknown"
            ),
            "growth_frequency": round(
                len(growth_data) / len(df), 2
            ),  # Growth mentions per entry
        }

        # Extract specific insights
        growth_insights = self._extract_specific_growth_insights(df)
        growth_analysis.update(growth_insights)

        return growth_analysis

    def _extract_specific_growth_insights(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract specific learning and growth insights from entries."""
        insights = {"learnings": [], "goals": [], "challenges": [], "achievements": []}

        for _, row in df.iterrows():
            text = row["text"]

            # Extract learnings
            for pattern in self.growth_patterns["learning"]:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    insights["learnings"].append(
                        {
                            "insight": match.strip(),
                            "date": row.get("timestamp", "unknown"),
                        }
                    )

            # Extract goals
            for pattern in self.growth_patterns["goals"]:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    insights["goals"].append(
                        {"goal": match.strip(), "date": row.get("timestamp", "unknown")}
                    )

            # Extract challenges
            for pattern in self.growth_patterns["challenges"]:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    insights["challenges"].append(
                        {
                            "challenge": match.strip(),
                            "date": row.get("timestamp", "unknown"),
                        }
                    )

            # Extract achievements
            for pattern in self.growth_patterns["achievements"]:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    insights["achievements"].append(
                        {
                            "achievement": match.strip(),
                            "date": row.get("timestamp", "unknown"),
                        }
                    )

        # Limit results and sort by date if available
        for key in insights:
            insights[key] = insights[key][:10]  # Keep top 10 of each

        return insights

    def _analyze_reflection_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze the quality and depth of reflection in entries."""
        quality_analysis = {
            "average_reflection_depth": round(df["reflection_depth"].mean(), 3),
            "deep_reflection_percentage": round(
                (len(df[df["reflection_depth"] >= 0.3]) / len(df)) * 100, 1
            ),
            "reflection_trends": {},
        }

        # Analyze reflection by word count
        if "word_count" in df.columns:
            quality_analysis["word_count_analysis"] = {
                "average_words_per_entry": round(df["word_count"].mean(), 1),
                "longest_entry": int(df["word_count"].max()),
                "substantial_entries_percentage": round(
                    (len(df[df["word_count"] >= 100]) / len(df)) * 100, 1
                ),
            }

        # Reflection quality over time
        if "timestamp" in df.columns:
            df_with_dates = df[df["timestamp"].notna()].copy()
            if not df_with_dates.empty:
                df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])
                df_with_dates = df_with_dates.sort_values("timestamp")

                # Calculate reflection trend
                if len(df_with_dates) > 2:
                    reflection_trend = np.polyfit(
                        range(len(df_with_dates)), df_with_dates["reflection_depth"], 1
                    )[0]
                    quality_analysis["reflection_trends"]["improving"] = (
                        reflection_trend > 0
                    )
                    quality_analysis["reflection_trends"]["trend_strength"] = abs(
                        reflection_trend
                    )

        return quality_analysis

    def _analyze_temporal_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze when journaling typically occurs."""
        if "timestamp" not in df.columns or df["timestamp"].isna().all():
            return {"error": "No timestamp data available"}

        df_with_dates = df[df["timestamp"].notna()].copy()
        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])

        temporal_patterns = {}

        # Time of day patterns
        df_with_dates["hour"] = df_with_dates["timestamp"].dt.hour
        hourly_counts = df_with_dates["hour"].value_counts()

        temporal_patterns["journaling_habits"] = {
            "preferred_time": {
                "hour": int(hourly_counts.index[0]),
                "period": self._get_time_period(hourly_counts.index[0]),
            },
            "consistency_score": (
                round(1 - (hourly_counts.std() / hourly_counts.mean()), 2)
                if hourly_counts.mean() > 0
                else 0
            ),
        }

        # Day of week patterns
        df_with_dates["weekday"] = df_with_dates["timestamp"].dt.day_name()
        weekday_counts = df_with_dates["weekday"].value_counts()

        temporal_patterns["weekly_patterns"] = {
            "most_active_day": weekday_counts.index[0],
            "weekday_distribution": {
                day: int(count) for day, count in weekday_counts.items()
            },
        }

        # Journaling frequency
        df_with_dates["date"] = df_with_dates["timestamp"].dt.date
        daily_entries = df_with_dates.groupby("date").size()

        temporal_patterns["frequency_analysis"] = {
            "average_entries_per_day": round(daily_entries.mean(), 1),
            "most_productive_day": {
                "date": str(daily_entries.idxmax()),
                "entries": int(daily_entries.max()),
            },
            "journaling_streak": self._calculate_journaling_streak(daily_entries.index),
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

    def _calculate_journaling_streak(self, journal_dates) -> int:
        """Calculate longest consecutive journaling streak."""
        if not journal_dates:
            return 0

        journal_dates = sorted(journal_dates)
        current_streak = 1
        longest_streak = 1

        for i in range(1, len(journal_dates)):
            if (journal_dates[i] - journal_dates[i - 1]).days == 1:
                current_streak += 1
                longest_streak = max(longest_streak, current_streak)
            else:
                current_streak = 1

        return longest_streak

    def _analyze_mood_correlations(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze correlations between mood and various factors."""
        correlations = {}

        if "timestamp" in df.columns:
            df_with_dates = df[df["timestamp"].notna()].copy()
            df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])

            # Day of week mood patterns
            df_with_dates["weekday"] = df_with_dates["timestamp"].dt.day_name()
            weekday_mood = df_with_dates.groupby("weekday")["sentiment_score"].mean()

            correlations["weekday_mood"] = {
                "happiest_day": weekday_mood.idxmax(),
                "most_challenging_day": weekday_mood.idxmin(),
                "mood_variation": round(weekday_mood.max() - weekday_mood.min(), 3),
            }

            # Time of day mood patterns
            df_with_dates["hour"] = df_with_dates["timestamp"].dt.hour
            hourly_mood = df_with_dates.groupby("hour")["sentiment_score"].mean()

            if not hourly_mood.empty:
                correlations["time_mood"] = {
                    "peak_mood_hour": int(hourly_mood.idxmax()),
                    "lowest_mood_hour": int(hourly_mood.idxmin()),
                    "mood_range": round(hourly_mood.max() - hourly_mood.min(), 3),
                }

        # Theme-mood correlations
        theme_mood_correlation = {}
        for _, row in df.iterrows():
            if row["life_themes"]:
                themes = [t.strip() for t in row["life_themes"].split(",")]
                for theme in themes:
                    if theme not in theme_mood_correlation:
                        theme_mood_correlation[theme] = []
                    theme_mood_correlation[theme].append(row["sentiment_score"])

        if theme_mood_correlation:
            theme_avg_mood = {
                theme: np.mean(scores)
                for theme, scores in theme_mood_correlation.items()
                if len(scores) >= 2
            }

            if theme_avg_mood:
                correlations["theme_mood"] = {
                    "most_positive_theme": max(theme_avg_mood, key=theme_avg_mood.get),
                    "most_challenging_theme": min(
                        theme_avg_mood, key=theme_avg_mood.get
                    ),
                    "theme_mood_scores": {
                        k: round(v, 3) for k, v in theme_avg_mood.items()
                    },
                }

        return correlations

    def _analyze_writing_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze writing style and patterns."""
        writing_patterns = {
            "entry_length": {
                "average_words": round(df["word_count"].mean(), 1),
                "longest_entry": int(df["word_count"].max()),
                "shortest_entry": int(df["word_count"].min()),
            },
            "writing_style": self._analyze_writing_style(df),
            "vocabulary_analysis": self._analyze_vocabulary_patterns(df),
        }

        return writing_patterns

    def _analyze_writing_style(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze writing style characteristics."""
        style_analysis = {}

        all_text = " ".join(df["text"].astype(str))

        # Sentence structure
        sentences = re.split(r"[.!?]+", all_text)
        sentences = [s.strip() for s in sentences if s.strip()]

        if sentences:
            avg_sentence_length = np.mean([len(s.split()) for s in sentences])
            style_analysis["sentence_structure"] = {
                "average_sentence_length": round(avg_sentence_length, 1),
                "total_sentences": len(sentences),
            }

        # Question usage (indicates self-reflection)
        question_count = all_text.count("?")
        style_analysis["question_usage"] = {
            "questions_per_entry": round(question_count / len(df), 1),
            "reflective_style": question_count
            > len(df),  # More than one question per entry
        }

        # Exclamation usage (indicates emotional expression)
        exclamation_count = all_text.count("!")
        style_analysis["emotional_expression"] = {
            "exclamations_per_entry": round(exclamation_count / len(df), 1),
            "expressive_style": exclamation_count > len(df) * 2,
        }

        return style_analysis

    def _analyze_vocabulary_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze vocabulary usage patterns."""
        all_words = []
        for text in df["text"]:
            words = re.findall(r"\b\w+\b", str(text).lower())
            all_words.extend(words)

        if not all_words:
            return {}

        word_counts = Counter(all_words)
        unique_words = len(word_counts)
        total_words = len(all_words)

        # Remove common stop words for more meaningful analysis
        stop_words = {
            "the",
            "a",
            "an",
            "and",
            "or",
            "but",
            "in",
            "on",
            "at",
            "to",
            "for",
            "of",
            "with",
            "by",
            "i",
            "you",
            "he",
            "she",
            "it",
            "we",
            "they",
            "me",
            "him",
            "her",
            "us",
            "them",
            "my",
            "your",
            "his",
            "her",
            "its",
            "our",
            "their",
            "is",
            "was",
            "are",
            "were",
            "be",
            "been",
            "have",
            "has",
            "had",
            "do",
            "does",
            "did",
            "will",
            "would",
            "could",
            "should",
        }

        meaningful_words = Counter(
            {
                word: count
                for word, count in word_counts.items()
                if word not in stop_words and len(word) > 2
            }
        )

        vocabulary_analysis = {
            "vocabulary_richness": (
                round(unique_words / total_words, 3) if total_words > 0 else 0
            ),
            "total_unique_words": unique_words,
            "most_used_meaningful_words": [
                {"word": word, "count": count}
                for word, count in meaningful_words.most_common(10)
            ],
        }

        return vocabulary_analysis

    def _extract_key_insights(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Extract key insights and memorable moments from journal entries."""
        insights = []

        # Find entries with high emotional intensity
        high_emotion_entries = df[df["emotion_intensity"] >= 0.5]
        for _, row in high_emotion_entries.iterrows():
            insights.append(
                {
                    "type": "emotional_moment",
                    "emotion": row["primary_emotion"],
                    "intensity": round(row["emotion_intensity"], 2),
                    "excerpt": row["text"][:150]
                    + ("..." if len(row["text"]) > 150 else ""),
                    "date": row.get("timestamp", "unknown"),
                }
            )

        # Find entries with high reflection depth
        deep_reflection_entries = df[df["reflection_depth"] >= 0.4]
        for _, row in deep_reflection_entries.iterrows():
            insights.append(
                {
                    "type": "deep_reflection",
                    "depth_score": round(row["reflection_depth"], 2),
                    "excerpt": row["text"][:150]
                    + ("..." if len(row["text"]) > 150 else ""),
                    "date": row.get("timestamp", "unknown"),
                }
            )

        # Sort by date and limit results
        insights = sorted(insights, key=lambda x: x.get("date", ""), reverse=True)[:10]

        return insights

    def _identify_emotional_milestones(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Identify significant emotional milestones or turning points."""
        milestones = []

        if "timestamp" not in df.columns or len(df) < 5:
            return milestones

        df_with_dates = df[df["timestamp"].notna()].copy()
        if df_with_dates.empty:
            return milestones

        df_with_dates = df_with_dates.sort_values("timestamp")

        # Find significant sentiment changes
        df_with_dates["sentiment_rolling"] = (
            df_with_dates["sentiment_score"].rolling(window=3).mean()
        )
        df_with_dates["sentiment_change"] = df_with_dates["sentiment_rolling"].diff()

        # Identify major positive and negative turns
        major_positive_turns = df_with_dates[df_with_dates["sentiment_change"] >= 0.3]
        major_negative_turns = df_with_dates[df_with_dates["sentiment_change"] <= -0.3]

        for _, row in major_positive_turns.iterrows():
            milestones.append(
                {
                    "type": "positive_turning_point",
                    "date": row["timestamp"],
                    "sentiment_change": round(row["sentiment_change"], 3),
                    "excerpt": row["text"][:100]
                    + ("..." if len(row["text"]) > 100 else ""),
                }
            )

        for _, row in major_negative_turns.iterrows():
            milestones.append(
                {
                    "type": "challenging_period",
                    "date": row["timestamp"],
                    "sentiment_change": round(row["sentiment_change"], 3),
                    "excerpt": row["text"][:100]
                    + ("..." if len(row["text"]) > 100 else ""),
                }
            )

        return sorted(milestones, key=lambda x: x["date"])[:5]

    def _analyze_growth_trajectory(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze overall personal growth trajectory."""
        if "timestamp" not in df.columns or len(df) < 3:
            return {"error": "Insufficient data for growth trajectory analysis"}

        df_with_dates = df[df["timestamp"].notna()].copy()
        df_with_dates = df_with_dates.sort_values("timestamp")

        trajectory = {}

        # Overall emotional growth
        first_third = df_with_dates.iloc[: len(df_with_dates) // 3][
            "sentiment_score"
        ].mean()
        last_third = df_with_dates.iloc[-len(df_with_dates) // 3 :][
            "sentiment_score"
        ].mean()

        trajectory["emotional_growth"] = {
            "overall_trend": (
                "positive"
                if last_third > first_third + 0.1
                else "negative" if last_third < first_third - 0.1 else "stable"
            ),
            "growth_magnitude": round(last_third - first_third, 3),
        }

        # Reflection depth growth
        first_third_depth = df_with_dates.iloc[: len(df_with_dates) // 3][
            "reflection_depth"
        ].mean()
        last_third_depth = df_with_dates.iloc[-len(df_with_dates) // 3 :][
            "reflection_depth"
        ].mean()

        trajectory["reflection_growth"] = {
            "trend": (
                "improving"
                if last_third_depth > first_third_depth + 0.05
                else (
                    "declining"
                    if last_third_depth < first_third_depth - 0.05
                    else "stable"
                )
            ),
            "depth_change": round(last_third_depth - first_third_depth, 3),
        }

        # Growth indicator frequency over time
        df_with_dates["has_growth"] = df_with_dates["growth_indicators"].str.len() > 0
        growth_trend = df_with_dates["has_growth"].rolling(window=5).mean()

        if len(growth_trend) > 1:
            trajectory["growth_awareness"] = {
                "trend": (
                    "increasing"
                    if growth_trend.iloc[-1] > growth_trend.iloc[0]
                    else "stable"
                ),
                "current_level": round(growth_trend.iloc[-1], 2),
            }

        return trajectory
