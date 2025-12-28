"""
Sentiment Analyzer for Digital Life Wrapped
Advanced sentiment analysis for text data across multiple sources
"""

import re
from datetime import datetime
from collections import defaultdict, Counter
from typing import Dict, List
import pandas as pd
import numpy as np
from textblob import TextBlob


class SentimentAnalyzer:
    """Advanced sentiment analysis for various text data sources."""

    def __init__(self):
        self.emotion_keywords = {
            "joy": [
                "happy",
                "joy",
                "excited",
                "amazing",
                "wonderful",
                "fantastic",
                "great",
                "awesome",
                "love",
                "perfect",
                "brilliant",
                "excellent",
                "thrilled",
                "delighted",
                "cheerful",
                "ecstatic",
                "blissful",
                "elated",
                "overjoyed",
                "celebration",
                "party",
                "fun",
            ],
            "sadness": [
                "sad",
                "depressed",
                "disappointed",
                "upset",
                "crying",
                "tears",
                "lonely",
                "heartbroken",
                "devastated",
                "miserable",
                "gloomy",
                "melancholy",
                "grief",
                "sorrow",
                "despair",
                "down",
                "blue",
                "hurt",
                "painful",
                "loss",
            ],
            "anger": [
                "angry",
                "mad",
                "furious",
                "rage",
                "hate",
                "annoyed",
                "irritated",
                "frustrated",
                "pissed",
                "outraged",
                "livid",
                "enraged",
                "hostile",
                "resentful",
                "bitter",
                "disgusted",
                "indignant",
                "irate",
                "agitated",
                "aggressive",
            ],
            "fear": [
                "scared",
                "afraid",
                "fearful",
                "terrified",
                "nervous",
                "anxious",
                "worried",
                "panic",
                "frightened",
                "intimidated",
                "apprehensive",
                "concerned",
                "uneasy",
                "stressed",
                "tense",
                "paranoid",
                "alarmed",
                "distressed",
            ],
            "surprise": [
                "surprised",
                "shocked",
                "amazed",
                "astonished",
                "stunned",
                "bewildered",
                "confused",
                "unexpected",
                "sudden",
                "wow",
                "omg",
                "incredible",
                "unbelievable",
            ],
            "disgust": [
                "disgusted",
                "revolted",
                "repulsed",
                "sickened",
                "nauseated",
                "appalled",
                "horrified",
                "gross",
                "yuck",
                "ew",
                "terrible",
                "awful",
                "horrible",
            ],
        }

        self.positive_intensifiers = [
            "very",
            "really",
            "extremely",
            "absolutely",
            "totally",
            "completely",
        ]
        self.negative_intensifiers = [
            "not",
            "don't",
            "won't",
            "can't",
            "shouldn't",
            "wouldn't",
        ]

    def analyze_sentiment_comprehensive(self, text_data: List[Dict]) -> Dict:
        """Comprehensive sentiment analysis across all text data."""
        if not text_data:
            return {"error": "No text data provided"}

        # Convert to DataFrame
        df = pd.DataFrame(text_data)

        insights = {
            "overall_sentiment": self._analyze_overall_sentiment(df),
            "emotional_profile": self._analyze_emotional_profile(df),
            "temporal_sentiment": self._analyze_temporal_sentiment(df),
            "sentiment_triggers": self._analyze_sentiment_triggers(df),
            "communication_mood": self._analyze_communication_mood(df),
            "sentiment_stability": self._analyze_sentiment_stability(df),
            "positive_negative_ratio": self._calculate_sentiment_ratio(df),
            "mood_patterns": self._analyze_mood_patterns(df),
            "emotional_growth": self._analyze_emotional_growth(df),
            "top_stats": self._generate_sentiment_stats(df),
        }

        return insights

    def _analyze_overall_sentiment(self, df: pd.DataFrame) -> Dict:
        """Analyze overall sentiment across all text."""
        sentiment_data = {}

        if "text" not in df.columns:
            return sentiment_data

        # Calculate sentiment for each text
        sentiments = []
        polarities = []
        subjectivities = []

        for text in df["text"]:
            if isinstance(text, str) and len(text.strip()) > 3:
                try:
                    blob = TextBlob(text)
                    polarity = blob.sentiment.polarity  # -1 to 1
                    subjectivity = blob.sentiment.subjectivity  # 0 to 1

                    polarities.append(polarity)
                    subjectivities.append(subjectivity)

                    # Classify sentiment
                    if polarity > 0.1:
                        sentiments.append("positive")
                    elif polarity < -0.1:
                        sentiments.append("negative")
                    else:
                        sentiments.append("neutral")

                except Exception:
                    continue

        if sentiments:
            sentiment_counts = Counter(sentiments)
            total_texts = len(sentiments)

            sentiment_data["distribution"] = {
                "positive_count": sentiment_counts.get("positive", 0),
                "negative_count": sentiment_counts.get("negative", 0),
                "neutral_count": sentiment_counts.get("neutral", 0),
                "positive_percentage": round(
                    (sentiment_counts.get("positive", 0) / total_texts) * 100, 1
                ),
                "negative_percentage": round(
                    (sentiment_counts.get("negative", 0) / total_texts) * 100, 1
                ),
                "neutral_percentage": round(
                    (sentiment_counts.get("neutral", 0) / total_texts) * 100, 1
                ),
            }

            sentiment_data["averages"] = {
                "average_polarity": round(np.mean(polarities), 3),
                "average_subjectivity": round(np.mean(subjectivities), 3),
                "polarity_range": round(max(polarities) - min(polarities), 3),
                "sentiment_volatility": round(np.std(polarities), 3),
            }

            # Overall mood classification
            avg_polarity = np.mean(polarities)
            if avg_polarity > 0.3:
                mood = "Very Positive"
            elif avg_polarity > 0.1:
                mood = "Positive"
            elif avg_polarity > -0.1:
                mood = "Neutral"
            elif avg_polarity > -0.3:
                mood = "Negative"
            else:
                mood = "Very Negative"

            sentiment_data["overall_mood"] = {
                "classification": mood,
                "polarity_score": round(avg_polarity, 3),
            }

        return sentiment_data

    def _analyze_emotional_profile(self, df: pd.DataFrame) -> Dict:
        """Analyze specific emotions beyond basic sentiment."""
        emotion_data = {}

        if "text" not in df.columns:
            return emotion_data

        # Count emotion keywords in all text
        emotion_counts = defaultdict(int)
        emotion_texts = defaultdict(list)

        for text in df["text"]:
            if isinstance(text, str):
                text_lower = text.lower()
                for emotion, keywords in self.emotion_keywords.items():
                    for keyword in keywords:
                        if re.search(r"\b" + re.escape(keyword) + r"\b", text_lower):
                            emotion_counts[emotion] += 1
                            emotion_texts[emotion].append(
                                text[:100] + "..." if len(text) > 100 else text
                            )
                            break  # Count each text only once per emotion

        if emotion_counts:
            total_emotional_texts = sum(emotion_counts.values())

            emotion_data["emotion_distribution"] = {}
            for emotion, count in emotion_counts.items():
                emotion_data["emotion_distribution"][emotion] = {
                    "count": count,
                    "percentage": round((count / total_emotional_texts) * 100, 1),
                }

            # Dominant emotion
            dominant_emotion = max(emotion_counts, key=emotion_counts.get)
            emotion_data["dominant_emotion"] = {
                "emotion": dominant_emotion,
                "count": emotion_counts[dominant_emotion],
                "percentage": round(
                    (emotion_counts[dominant_emotion] / total_emotional_texts) * 100, 1
                ),
            }

            # Emotional range
            unique_emotions = len(
                [emotion for emotion, count in emotion_counts.items() if count > 0]
            )
            emotion_data["emotional_range"] = {
                "unique_emotions_expressed": unique_emotions,
                "emotional_diversity": round(
                    unique_emotions / len(self.emotion_keywords) * 100, 1
                ),
            }

        return emotion_data

    def _analyze_temporal_sentiment(self, df: pd.DataFrame) -> Dict:
        """Analyze how sentiment changes over time."""
        temporal_data = {}

        if "timestamp" not in df.columns or "text" not in df.columns:
            return temporal_data

        # Convert timestamp and filter valid data
        df_time = df.copy()
        df_time["timestamp"] = pd.to_datetime(df_time["timestamp"], errors="coerce")
        df_time = df_time[df_time["timestamp"].notna() & df_time["text"].notna()]

        if df_time.empty:
            return temporal_data

        # Calculate sentiment for each text with timestamp
        sentiment_over_time = []

        for _, row in df_time.iterrows():
            if isinstance(row["text"], str) and len(row["text"].strip()) > 3:
                try:
                    blob = TextBlob(row["text"])
                    polarity = blob.sentiment.polarity

                    sentiment_over_time.append(
                        {
                            "timestamp": row["timestamp"],
                            "polarity": polarity,
                            "month": row["timestamp"].strftime("%Y-%m"),
                            "hour": row["timestamp"].hour,
                            "day_of_week": row["timestamp"].day_name(),
                        }
                    )
                except Exception:
                    continue

        if sentiment_over_time:
            sentiment_df = pd.DataFrame(sentiment_over_time)

            # Monthly sentiment trends
            monthly_sentiment = (
                sentiment_df.groupby("month")["polarity"]
                .agg(["mean", "count"])
                .round(3)
            )

            if not monthly_sentiment.empty:
                best_month = monthly_sentiment["mean"].idxmax()
                worst_month = monthly_sentiment["mean"].idxmin()

                temporal_data["monthly_trends"] = {
                    "best_mood_month": {
                        "month": best_month,
                        "average_sentiment": float(
                            monthly_sentiment.loc[best_month, "mean"]
                        ),
                        "text_count": int(monthly_sentiment.loc[best_month, "count"]),
                    },
                    "worst_mood_month": {
                        "month": worst_month,
                        "average_sentiment": float(
                            monthly_sentiment.loc[worst_month, "mean"]
                        ),
                        "text_count": int(monthly_sentiment.loc[worst_month, "count"]),
                    },
                }

            # Hourly sentiment patterns
            hourly_sentiment = sentiment_df.groupby("hour")["polarity"].mean().round(3)

            if not hourly_sentiment.empty:
                best_hour = hourly_sentiment.idxmax()
                worst_hour = hourly_sentiment.idxmin()

                temporal_data["daily_patterns"] = {
                    "happiest_hour": {
                        "hour": int(best_hour),
                        "period": self._get_period_name(best_hour),
                        "average_sentiment": float(hourly_sentiment[best_hour]),
                    },
                    "lowest_mood_hour": {
                        "hour": int(worst_hour),
                        "period": self._get_period_name(worst_hour),
                        "average_sentiment": float(hourly_sentiment[worst_hour]),
                    },
                }

            # Day of week patterns
            daily_sentiment = (
                sentiment_df.groupby("day_of_week")["polarity"].mean().round(3)
            )

            if not daily_sentiment.empty:
                best_day = daily_sentiment.idxmax()
                worst_day = daily_sentiment.idxmin()

                temporal_data["weekly_patterns"] = {
                    "happiest_day": {
                        "day": best_day,
                        "average_sentiment": float(daily_sentiment[best_day]),
                    },
                    "most_challenging_day": {
                        "day": worst_day,
                        "average_sentiment": float(daily_sentiment[worst_day]),
                    },
                }

        return temporal_data

    def _analyze_sentiment_triggers(self, df: pd.DataFrame) -> Dict:
        """Identify what triggers positive and negative sentiment."""
        triggers = {}

        if "text" not in df.columns:
            return triggers

        positive_texts = []
        negative_texts = []

        # Collect very positive and very negative texts
        for text in df["text"]:
            if isinstance(text, str) and len(text.strip()) > 10:
                try:
                    blob = TextBlob(text)
                    polarity = blob.sentiment.polarity

                    if polarity > 0.5:  # Very positive
                        positive_texts.append(text.lower())
                    elif polarity < -0.5:  # Very negative
                        negative_texts.append(text.lower())

                except Exception:
                    continue

        # Analyze common words in positive and negative texts
        if positive_texts:
            positive_words = []
            for text in positive_texts:
                words = re.findall(r"\b[a-zA-Z]{3,}\b", text)
                positive_words.extend(words)

            positive_word_counts = Counter(positive_words)
            common_positive = [
                word
                for word, count in positive_word_counts.most_common(10)
                if word not in self.emotion_keywords.get("joy", [])
            ]

            triggers["positive_triggers"] = {
                "common_positive_words": common_positive[:5],
                "positive_text_count": len(positive_texts),
            }

        if negative_texts:
            negative_words = []
            for text in negative_texts:
                words = re.findall(r"\b[a-zA-Z]{3,}\b", text)
                negative_words.extend(words)

            negative_word_counts = Counter(negative_words)
            common_negative = [
                word
                for word, count in negative_word_counts.most_common(10)
                if word
                not in self.emotion_keywords.get("sadness", [])
                + self.emotion_keywords.get("anger", [])
            ]

            triggers["negative_triggers"] = {
                "common_negative_words": common_negative[:5],
                "negative_text_count": len(negative_texts),
            }

        return triggers

    def _analyze_communication_mood(self, df: pd.DataFrame) -> Dict:
        """Analyze mood specifically in communication contexts."""
        comm_mood = {}

        if "text" not in df.columns:
            return comm_mood

        # Analyze communication-specific patterns
        exclamation_usage = 0
        question_usage = 0
        caps_usage = 0
        total_texts = 0

        sentiment_by_length = defaultdict(list)

        for text in df["text"]:
            if isinstance(text, str) and text.strip():
                total_texts += 1

                # Count communication patterns
                exclamation_usage += text.count("!")
                question_usage += text.count("?")
                caps_usage += len(re.findall(r"[A-Z]{2,}", text))

                # Sentiment by message length
                try:
                    blob = TextBlob(text)
                    polarity = blob.sentiment.polarity

                    length_category = (
                        "short"
                        if len(text) < 50
                        else "medium" if len(text) < 200 else "long"
                    )
                    sentiment_by_length[length_category].append(polarity)
                except Exception:
                    continue

        if total_texts > 0:
            comm_mood["communication_style"] = {
                "exclamation_rate": round(exclamation_usage / total_texts, 2),
                "question_rate": round(question_usage / total_texts, 2),
                "caps_rate": round(caps_usage / total_texts, 2),
                "enthusiasm_level": (
                    "High"
                    if exclamation_usage / total_texts > 0.3
                    else "Medium" if exclamation_usage / total_texts > 0.1 else "Low"
                ),
            }

            # Sentiment by message length
            comm_mood["sentiment_by_length"] = {}
            for length, sentiments in sentiment_by_length.items():
                if sentiments:
                    comm_mood["sentiment_by_length"][length] = {
                        "average_sentiment": round(np.mean(sentiments), 3),
                        "message_count": len(sentiments),
                    }

        return comm_mood

    def _analyze_sentiment_stability(self, df: pd.DataFrame) -> Dict:
        """Analyze how stable or volatile sentiment is over time."""
        stability = {}

        if "timestamp" not in df.columns or "text" not in df.columns:
            return stability

        # Get sentiment over time
        df_time = df.copy()
        df_time["timestamp"] = pd.to_datetime(df_time["timestamp"], errors="coerce")
        df_time = df_time[df_time["timestamp"].notna() & df_time["text"].notna()]

        if df_time.empty:
            return stability

        sentiments_over_time = []

        for _, row in df_time.iterrows():
            if isinstance(row["text"], str) and len(row["text"].strip()) > 3:
                try:
                    blob = TextBlob(row["text"])
                    polarity = blob.sentiment.polarity
                    sentiments_over_time.append(
                        {"timestamp": row["timestamp"], "polarity": polarity}
                    )
                except Exception:
                    continue

        if len(sentiments_over_time) > 5:  # Need enough data points
            sentiments_df = pd.DataFrame(sentiments_over_time).sort_values("timestamp")
            polarities = sentiments_df["polarity"].values

            # Calculate stability metrics
            volatility = np.std(polarities)
            stability_score = max(0, 1 - volatility)  # Higher score = more stable

            # Calculate sentiment swings
            sentiment_changes = []
            for i in range(1, len(polarities)):
                change = abs(polarities[i] - polarities[i - 1])
                sentiment_changes.append(change)

            average_change = np.mean(sentiment_changes) if sentiment_changes else 0

            stability["stability_metrics"] = {
                "stability_score": round(stability_score, 3),
                "volatility": round(volatility, 3),
                "average_sentiment_change": round(average_change, 3),
                "stability_description": (
                    "High"
                    if stability_score > 0.7
                    else "Medium" if stability_score > 0.4 else "Variable"
                ),
            }

            # Identify major mood swings
            large_swings = [change for change in sentiment_changes if change > 0.5]
            stability["mood_swings"] = {
                "major_mood_swings": len(large_swings),
                "percentage_with_swings": (
                    round((len(large_swings) / len(sentiment_changes)) * 100, 1)
                    if sentiment_changes
                    else 0
                ),
            }

        return stability

    def _calculate_sentiment_ratio(self, df: pd.DataFrame) -> Dict:
        """Calculate various sentiment ratios and comparisons."""
        ratio_data = {}

        if "text" not in df.columns:
            return ratio_data

        positive_count = 0
        negative_count = 0
        neutral_count = 0

        for text in df["text"]:
            if isinstance(text, str) and len(text.strip()) > 3:
                try:
                    blob = TextBlob(text)
                    polarity = blob.sentiment.polarity

                    if polarity > 0.1:
                        positive_count += 1
                    elif polarity < -0.1:
                        negative_count += 1
                    else:
                        neutral_count += 1

                except Exception:
                    continue

        total_sentiment_texts = positive_count + negative_count + neutral_count

        if total_sentiment_texts > 0:
            ratio_data["sentiment_ratios"] = {
                "positive_to_negative_ratio": round(
                    positive_count / max(negative_count, 1), 2
                ),
                "positive_to_total_ratio": round(
                    positive_count / total_sentiment_texts, 2
                ),
                "negativity_rate": round(negative_count / total_sentiment_texts, 2),
                "optimism_score": round(
                    (positive_count - negative_count) / total_sentiment_texts * 100, 1
                ),
            }

            # Sentiment balance assessment
            if positive_count > negative_count * 2:
                balance = "Highly Positive"
            elif positive_count > negative_count:
                balance = "Positive"
            elif negative_count > positive_count * 2:
                balance = "Negative"
            elif negative_count > positive_count:
                balance = "Somewhat Negative"
            else:
                balance = "Balanced"

            ratio_data["sentiment_balance"] = {
                "overall_balance": balance,
                "positive_dominance": positive_count > negative_count,
            }

        return ratio_data

    def _analyze_mood_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze recurring mood patterns and cycles."""
        patterns = {}

        # This would be enhanced with more sophisticated pattern recognition
        # For now, provide basic pattern insights

        if "text" not in df.columns:
            return patterns

        # Simple pattern: emoji usage as mood indicator
        emoji_count = 0
        for text in df["text"]:
            if isinstance(text, str):
                # Basic emoji detection (simplified)
                emoji_count += len(re.findall(r"[😀-🙏]", text))

        patterns["expression_patterns"] = {
            "emoji_usage": emoji_count,
            "expressive_communication": emoji_count > len(df) * 0.2,
        }

        return patterns

    def _analyze_emotional_growth(self, df: pd.DataFrame) -> Dict:
        """Analyze emotional growth and changes over the year."""
        growth = {}

        if "timestamp" not in df.columns or "text" not in df.columns:
            return growth

        df_time = df.copy()
        df_time["timestamp"] = pd.to_datetime(df_time["timestamp"], errors="coerce")
        df_time = df_time[df_time["timestamp"].notna() & df_time["text"].notna()]

        if df_time.empty:
            return growth

        # Compare first half vs second half of year
        # Determine year from the data
        data_year = (
            df_time["timestamp"].dt.year.mode()[0]
            if not df_time.empty
            else datetime.now().year
        )
        mid_year = datetime(int(data_year), 7, 1)
        first_half = df_time[df_time["timestamp"] < mid_year]
        second_half = df_time[df_time["timestamp"] >= mid_year]

        if not first_half.empty and not second_half.empty:
            # Calculate average sentiment for each half
            h1_sentiments = []
            h2_sentiments = []

            for text in first_half["text"]:
                if isinstance(text, str) and len(text.strip()) > 3:
                    try:
                        blob = TextBlob(text)
                        h1_sentiments.append(blob.sentiment.polarity)
                    except Exception:
                        continue

            for text in second_half["text"]:
                if isinstance(text, str) and len(text.strip()) > 3:
                    try:
                        blob = TextBlob(text)
                        h2_sentiments.append(blob.sentiment.polarity)
                    except Exception:
                        continue

            if h1_sentiments and h2_sentiments:
                h1_avg = np.mean(h1_sentiments)
                h2_avg = np.mean(h2_sentiments)
                sentiment_change = h2_avg - h1_avg

                growth["yearly_emotional_growth"] = {
                    "first_half_average_sentiment": round(h1_avg, 3),
                    "second_half_average_sentiment": round(h2_avg, 3),
                    "sentiment_change": round(sentiment_change, 3),
                    "growth_direction": (
                        "Positive"
                        if sentiment_change > 0.05
                        else "Negative" if sentiment_change < -0.05 else "Stable"
                    ),
                    "growth_magnitude": (
                        "Significant"
                        if abs(sentiment_change) > 0.1
                        else "Moderate" if abs(sentiment_change) > 0.05 else "Minimal"
                    ),
                }

        return growth

    def _generate_sentiment_stats(self, df: pd.DataFrame) -> List[Dict]:
        """Generate top-level sentiment statistics."""
        stats = []

        if "text" not in df.columns:
            return stats

        # Calculate overall sentiment metrics
        positive_count = 0
        total_analyzed = 0

        for text in df["text"]:
            if isinstance(text, str) and len(text.strip()) > 3:
                try:
                    blob = TextBlob(text)
                    polarity = blob.sentiment.polarity
                    total_analyzed += 1

                    if polarity > 0.1:
                        positive_count += 1

                except Exception:
                    continue

        if total_analyzed > 0:
            positive_percentage = round((positive_count / total_analyzed) * 100, 1)

            stats.append(
                {
                    "title": "Your Positivity",
                    "value": f"{positive_percentage}%",
                    "description": "of your communications were positive",
                }
            )

            stats.append(
                {
                    "title": "Texts Analyzed",
                    "value": f"{total_analyzed:,}",
                    "description": "messages processed for sentiment",
                }
            )

            # Emotional range
            emotion_counts = defaultdict(int)
            for text in df["text"]:
                if isinstance(text, str):
                    text_lower = text.lower()
                    for emotion, keywords in self.emotion_keywords.items():
                        for keyword in keywords:
                            if keyword in text_lower:
                                emotion_counts[emotion] += 1
                                break

            unique_emotions = len(
                [emotion for emotion, count in emotion_counts.items() if count > 0]
            )
            if unique_emotions > 0:
                stats.append(
                    {
                        "title": "Emotional Range",
                        "value": f"{unique_emotions} emotions",
                        "description": "expressed throughout the year",
                    }
                )

        return stats

    def _get_period_name(self, hour: int) -> str:
        """Convert hour to period name."""
        if 6 <= hour < 12:
            return "morning"
        elif 12 <= hour < 18:
            return "afternoon"
        elif 18 <= hour < 22:
            return "evening"
        else:
            return "night"

    def generate_shareable_insights(self, insights: Dict) -> List[str]:
        """Generate shareable social media insights."""
        shareable = []

        # Overall mood
        overall = insights.get("overall_sentiment", {})
        overall_mood = overall.get("overall_mood", {})
        mood_class = overall_mood.get("classification", "")

        if mood_class:
            distribution = overall.get("distribution", {})
            positive_pct = distribution.get("positive_percentage", 0)
            shareable.append(
                f"✨ My mood: {mood_class} with {positive_pct}% positive vibes!"
            )

        # Emotional profile
        emotion_profile = insights.get("emotional_profile", {})
        dominant = emotion_profile.get("dominant_emotion", {})
        dominant_emotion = dominant.get("emotion", "")

        if dominant_emotion:
            emotion_pct = dominant.get("percentage", 0)
            emotion_emoji = {
                "joy": "😊",
                "sadness": "😢",
                "anger": "😠",
                "fear": "😰",
                "surprise": "😮",
                "disgust": "🤢",
            }.get(dominant_emotion, "💭")
            shareable.append(
                f"{emotion_emoji} My dominant emotion: {dominant_emotion.title()} ({emotion_pct}% of emotional expressions)"
            )

        # Temporal insights
        temporal = insights.get("temporal_sentiment", {})
        monthly = temporal.get("monthly_trends", {})
        best_month = monthly.get("best_mood_month", {})

        if best_month:
            month = best_month.get("month", "")
            if month:
                # Convert YYYY-MM to month name
                try:
                    month_name = datetime.strptime(month, "%Y-%m").strftime("%B")
                    shareable.append(f"📅 {month_name} was my happiest month!")
                except ValueError:
                    pass

        # Daily patterns
        daily = temporal.get("daily_patterns", {})
        happiest_hour = daily.get("happiest_hour", {})

        if happiest_hour:
            period = happiest_hour.get("period", "")
            if period:
                shareable.append(
                    f"🌅 I'm happiest in the {period} - that's when my mood peaks!"
                )

        # Sentiment growth
        growth = insights.get("emotional_growth", {})
        yearly_growth = growth.get("yearly_emotional_growth", {})
        growth_direction = yearly_growth.get("growth_direction", "")

        if growth_direction == "Positive":
            shareable.append(
                "📈 Emotional growth: My mood improved throughout the year!"
            )
        elif growth_direction == "Stable":
            shareable.append("⚖️ Stayed emotionally consistent throughout the year!")

        return shareable
