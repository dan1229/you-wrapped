"""
Text Analyzer for Digital Life Wrapped
Analyzes text messages and documents for communication patterns and insights
"""

import re
from collections import defaultdict, Counter
from typing import Dict, List
import pandas as pd
import numpy as np
from textblob import TextBlob


class TextAnalyzer:
    """Analyzes text data to generate communication insights."""

    def __init__(self):
        self.common_words = {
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
            "from",
            "up",
            "about",
            "into",
            "through",
            "during",
            "before",
            "after",
            "above",
            "below",
            "between",
            "among",
            "throughout",
            "despite",
            "towards",
            "upon",
            "concerning",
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
            "mine",
            "yours",
            "theirs",
            "myself",
            "yourself",
            "himself",
            "herself",
            "itself",
            "ourselves",
            "yourselves",
            "themselves",
            "what",
            "which",
            "who",
            "whom",
            "whose",
            "where",
            "when",
            "why",
            "how",
            "all",
            "any",
            "both",
            "each",
            "few",
            "more",
            "most",
            "other",
            "some",
            "such",
            "no",
            "nor",
            "not",
            "only",
            "own",
            "same",
            "so",
            "than",
            "too",
            "very",
            "s",
            "t",
            "can",
            "will",
            "just",
            "don",
            "should",
            "now",
            "like",
            "get",
            "got",
            "go",
            "went",
            "going",
            "come",
            "came",
            "coming",
            "know",
            "think",
            "see",
            "want",
            "say",
            "said",
            "take",
            "make",
            "good",
            "time",
            "way",
            "day",
            "man",
            "thing",
            "woman",
            "life",
            "work",
            "world",
            "year",
            "back",
            "home",
            "right",
            "out",
            "new",
            "look",
            "use",
            "find",
            "give",
            "tell",
            "become",
            "leave",
            "call",
            "try",
            "ask",
            "need",
            "seem",
            "feel",
            "become",
            "hand",
            "eye",
            "place",
            "week",
            "case",
            "part",
            "government",
            "company",
            "number",
            "group",
            "problem",
            "fact",
        }

    def analyze_messages(self, messages: List[Dict]) -> Dict:
        """Generate comprehensive text message insights."""
        if not messages:
            return {"error": "No message data provided"}

        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(messages)

        # Clean and prepare data
        df = self._clean_message_data(df)

        insights = {
            "total_messages": len(messages),
            "communication_patterns": self._analyze_communication_patterns(df),
            "vocabulary_insights": self._analyze_vocabulary(df),
            "sentiment_analysis": self._analyze_sentiment(df),
            "temporal_patterns": self._analyze_temporal_patterns(df),
            "conversation_insights": self._analyze_conversations(df),
            "platform_breakdown": self._analyze_platforms(df),
            "top_stats": self._generate_top_stats(df),
            "growth_metrics": self._analyze_growth_patterns(df),
            "communication_style": self._analyze_communication_style(df),
        }

        return insights

    def _clean_message_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and prepare message data for analysis."""
        # Remove empty messages
        df = df[df["text"].notna() & (df["text"] != "")]

        # Convert timestamp to datetime
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

        # Add derived columns
        df["text_length"] = df["text"].str.len()
        df["word_count"] = df["text"].apply(lambda x: len(str(x).split()))

        # Clean text for analysis
        df["clean_text"] = df["text"].apply(self._clean_text)

        return df

    def _clean_text(self, text: str) -> str:
        """Clean text for analysis."""
        if not isinstance(text, str):
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove URLs
        text = re.sub(r"http\S+|www\.\S+", "", text)

        # Remove mentions and hashtags (but keep the words)
        text = re.sub(r"[@#](\w+)", r"\1", text)

        # Remove excessive punctuation
        text = re.sub(r"[.]{2,}", ".", text)
        text = re.sub(r"[!]{2,}", "!", text)
        text = re.sub(r"[?]{2,}", "?", text)

        # Remove extra whitespace
        text = re.sub(r"\s+", " ", text).strip()

        return text

    def _analyze_communication_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze communication patterns and habits."""
        patterns = {}

        if "sender" in df.columns:
            # Message distribution by sender
            sender_counts = df["sender"].value_counts()
            total_messages = len(df)

            patterns["message_distribution"] = {}
            for sender in sender_counts.index[:10]:  # Top 10 senders
                count = sender_counts[sender]
                patterns["message_distribution"][sender] = {
                    "count": int(count),
                    "percentage": round((count / total_messages) * 100, 1),
                }

            # Most active conversation partner
            if len(sender_counts) > 1:
                top_contact = (
                    sender_counts.index[1]
                    if sender_counts.index[0] == "Me"
                    else sender_counts.index[0]
                )
                patterns["top_conversation_partner"] = {
                    "contact": top_contact,
                    "message_count": int(sender_counts[top_contact]),
                    "percentage": round(
                        (sender_counts[top_contact] / total_messages) * 100, 1
                    ),
                }

        # Message length analysis
        if "word_count" in df.columns:
            patterns["message_length"] = {
                "average_words": round(df["word_count"].mean(), 1),
                "median_words": int(df["word_count"].median()),
                "longest_message": int(df["word_count"].max()),
                "short_messages_percentage": round(
                    (len(df[df["word_count"] <= 5]) / len(df)) * 100, 1
                ),
            }

        return patterns

    def _analyze_vocabulary(self, df: pd.DataFrame) -> Dict:
        """Analyze vocabulary usage and growth."""
        vocabulary = {}

        # Extract all words
        all_words = []
        unique_words = set()

        for text in df["clean_text"]:
            if isinstance(text, str):
                words = [
                    word for word in text.split() if word.isalpha() and len(word) > 2
                ]
                all_words.extend(words)
                unique_words.update(words)

        if all_words:
            # Remove common words for more interesting analysis
            meaningful_words = [
                word for word in all_words if word not in self.common_words
            ]
            unique_meaningful_words = set(meaningful_words)

            vocabulary["total_words"] = len(all_words)
            vocabulary["unique_words"] = len(unique_words)
            vocabulary["meaningful_unique_words"] = len(unique_meaningful_words)
            vocabulary["vocabulary_richness"] = (
                round(len(unique_words) / len(all_words), 3) if all_words else 0
            )

            # Most frequent words
            word_counts = Counter(meaningful_words)
            vocabulary["top_words"] = [
                {"word": word, "count": count}
                for word, count in word_counts.most_common(20)
            ]

            # Vocabulary diversity by month
            if "timestamp" in df.columns:
                monthly_vocab = self._analyze_monthly_vocabulary(df)
                vocabulary.update(monthly_vocab)

        return vocabulary

    def _analyze_monthly_vocabulary(self, df: pd.DataFrame) -> Dict:
        """Analyze vocabulary growth over time."""
        monthly_data = {}
        df_with_dates = df[df["timestamp"].notna()].copy()

        if not df_with_dates.empty:
            df_with_dates["month"] = df_with_dates["timestamp"].dt.to_period("M")
            months = df_with_dates["month"].unique()

            monthly_vocab_sizes = []
            cumulative_words = set()

            for month in sorted(months):
                month_df = df_with_dates[df_with_dates["month"] == month]
                month_words = set()

                for text in month_df["clean_text"]:
                    if isinstance(text, str):
                        words = [
                            word
                            for word in text.split()
                            if word.isalpha()
                            and len(word) > 2
                            and word not in self.common_words
                        ]
                        month_words.update(words)

                monthly_vocab_sizes.append(len(month_words))
                cumulative_words.update(month_words)

                monthly_data[str(month)] = {
                    "new_words": len(month_words),
                    "cumulative_vocabulary": len(cumulative_words),
                }

            # Vocabulary growth metrics
            if monthly_vocab_sizes:
                peak_month = months[np.argmax(monthly_vocab_sizes)]
                monthly_data["vocabulary_growth"] = {
                    "peak_month": str(peak_month),
                    "peak_month_new_words": max(monthly_vocab_sizes),
                    "average_monthly_new_words": round(np.mean(monthly_vocab_sizes), 1),
                }

        return monthly_data

    def _analyze_sentiment(self, df: pd.DataFrame) -> Dict:
        """Analyze sentiment patterns in messages."""
        sentiment_data = {}

        sentiments = []
        monthly_sentiments = defaultdict(list)

        for _, row in df.iterrows():
            if isinstance(row["text"], str) and len(row["text"]) > 10:
                try:
                    blob = TextBlob(row["text"])
                    polarity = blob.sentiment.polarity  # -1 to 1

                    sentiments.append(polarity)

                    # Track by month if timestamp available
                    if "timestamp" in row and pd.notna(row["timestamp"]):
                        month = row["timestamp"].strftime("%Y-%m")
                        monthly_sentiments[month].append(polarity)

                except Exception:
                    continue

        if sentiments:
            sentiment_data["overall_sentiment"] = {
                "average_polarity": round(np.mean(sentiments), 3),
                "positive_percentage": round(
                    (len([s for s in sentiments if s > 0.1]) / len(sentiments)) * 100, 1
                ),
                "negative_percentage": round(
                    (len([s for s in sentiments if s < -0.1]) / len(sentiments)) * 100,
                    1,
                ),
                "neutral_percentage": round(
                    (len([s for s in sentiments if -0.1 <= s <= 0.1]) / len(sentiments))
                    * 100,
                    1,
                ),
            }

            # Monthly sentiment trends
            if monthly_sentiments:
                monthly_avg = {}
                for month, month_sentiments in monthly_sentiments.items():
                    if month_sentiments:
                        monthly_avg[month] = round(np.mean(month_sentiments), 3)

                if monthly_avg:
                    most_positive_month = max(monthly_avg, key=monthly_avg.get)
                    most_negative_month = min(monthly_avg, key=monthly_avg.get)

                    sentiment_data["monthly_trends"] = {
                        "most_positive_month": {
                            "month": most_positive_month,
                            "average_sentiment": monthly_avg[most_positive_month],
                        },
                        "most_negative_month": {
                            "month": most_negative_month,
                            "average_sentiment": monthly_avg[most_negative_month],
                        },
                    }

        return sentiment_data

    def _analyze_temporal_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze when messages are sent throughout the day and year."""
        temporal = {}

        if "timestamp" in df.columns:
            df_with_dates = df[df["timestamp"].notna()].copy()

            if not df_with_dates.empty:
                # Hour analysis
                df_with_dates["hour"] = df_with_dates["timestamp"].dt.hour
                hourly_counts = df_with_dates["hour"].value_counts().sort_index()

                peak_hour = hourly_counts.idxmax()
                temporal["messaging_patterns"] = {
                    "peak_hour": int(peak_hour),
                    "peak_period": self._get_period_name(peak_hour),
                    "peak_hour_percentage": round(
                        (hourly_counts[peak_hour] / len(df_with_dates)) * 100, 1
                    ),
                }

                # Day of week analysis
                df_with_dates["day_of_week"] = df_with_dates["timestamp"].dt.day_name()
                dow_counts = df_with_dates["day_of_week"].value_counts()

                temporal["favorite_day"] = {
                    "day": dow_counts.index[0],
                    "percentage": round(
                        (dow_counts.iloc[0] / len(df_with_dates)) * 100, 1
                    ),
                }

                # Night owl vs early bird
                late_night = len(df_with_dates[df_with_dates["hour"] >= 22])
                early_morning = len(df_with_dates[df_with_dates["hour"] <= 6])
                total_messages = len(df_with_dates)

                temporal["communication_style"] = {
                    "night_owl_percentage": round(
                        (late_night / total_messages) * 100, 1
                    ),
                    "early_bird_percentage": round(
                        (early_morning / total_messages) * 100, 1
                    ),
                    "is_night_owl": late_night > early_morning,
                }

        return temporal

    def _analyze_conversations(self, df: pd.DataFrame) -> Dict:
        """Analyze conversation dynamics and response patterns."""
        conversations = {}

        if "sender" in df.columns and "timestamp" in df.columns:
            df_sorted = df.sort_values("timestamp")

            # Response time analysis (simplified)
            response_times = []
            conversation_lengths = []
            current_conversation = []

            for i in range(1, len(df_sorted)):
                current_msg = df_sorted.iloc[i]
                prev_msg = df_sorted.iloc[i - 1]

                if pd.notna(current_msg["timestamp"]) and pd.notna(
                    prev_msg["timestamp"]
                ):
                    time_diff = (
                        current_msg["timestamp"] - prev_msg["timestamp"]
                    ).total_seconds() / 60  # minutes

                    # If messages are from different senders and within reasonable time
                    if current_msg["sender"] != prev_msg["sender"] and time_diff < 60:
                        response_times.append(time_diff)

                    # Track conversation length
                    if (
                        time_diff < 30
                    ):  # Messages within 30 minutes are part of same conversation
                        current_conversation.append(current_msg)
                    else:
                        if current_conversation:
                            conversation_lengths.append(len(current_conversation))
                        current_conversation = [current_msg]

            if response_times:
                conversations["response_patterns"] = {
                    "average_response_time_minutes": round(np.mean(response_times), 1),
                    "median_response_time_minutes": round(np.median(response_times), 1),
                    "quick_responder": np.median(response_times)
                    < 5,  # Less than 5 minutes
                }

            if conversation_lengths:
                conversations["conversation_dynamics"] = {
                    "average_conversation_length": round(
                        np.mean(conversation_lengths), 1
                    ),
                    "longest_conversation": max(conversation_lengths),
                }

        return conversations

    def _analyze_platforms(self, df: pd.DataFrame) -> Dict:
        """Analyze usage across different platforms."""
        platforms = {}

        if "platform" in df.columns:
            platform_counts = df["platform"].value_counts()
            total = len(df)

            platforms["platform_distribution"] = {}
            for platform in platform_counts.index:
                count = platform_counts[platform]
                platforms["platform_distribution"][platform] = {
                    "count": int(count),
                    "percentage": round((count / total) * 100, 1),
                }

            platforms["primary_platform"] = {
                "platform": platform_counts.index[0],
                "percentage": round((platform_counts.iloc[0] / total) * 100, 1),
            }

        return platforms

    def _generate_top_stats(self, df: pd.DataFrame) -> List[Dict]:
        """Generate engaging top-level statistics."""
        stats = []

        total_messages = len(df)
        stats.append(
            {
                "title": "Your Digital Conversations",
                "value": f"{total_messages:,} messages",
                "description": "sent and received this year",
            }
        )

        # Total words
        if "word_count" in df.columns:
            total_words = df["word_count"].sum()
            stats.append(
                {
                    "title": "Words Exchanged",
                    "value": f"{total_words:,} words",
                    "description": "in all your conversations",
                }
            )

        # Average message length
        if "word_count" in df.columns:
            avg_length = df["word_count"].mean()
            stats.append(
                {
                    "title": "Average Message Length",
                    "value": f"{avg_length:.1f} words",
                    "description": "per message",
                }
            )

        return stats

    def _analyze_growth_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze messaging growth and patterns over time."""
        growth = {}

        if "timestamp" in df.columns:
            df_with_dates = df[df["timestamp"].notna()].copy()

            if not df_with_dates.empty:
                # Monthly message counts
                df_with_dates["month"] = df_with_dates["timestamp"].dt.to_period("M")
                monthly_counts = df_with_dates["month"].value_counts().sort_index()

                if len(monthly_counts) > 1:
                    # Find peak messaging month
                    peak_month = monthly_counts.idxmax()
                    growth["peak_messaging_month"] = {
                        "month": str(peak_month),
                        "message_count": int(monthly_counts[peak_month]),
                    }

                    # Calculate growth trends
                    h1_months = monthly_counts[:6]  # First half of year
                    h2_months = monthly_counts[6:]  # Second half of year

                    if len(h1_months) > 0 and len(h2_months) > 0:
                        h1_avg = h1_months.mean()
                        h2_avg = h2_months.mean()
                        growth_percentage = ((h2_avg - h1_avg) / h1_avg) * 100

                        growth["yearly_trend"] = {
                            "first_half_average": round(h1_avg, 1),
                            "second_half_average": round(h2_avg, 1),
                            "growth_percentage": round(growth_percentage, 1),
                            "trend": (
                                "increasing"
                                if growth_percentage > 5
                                else (
                                    "decreasing" if growth_percentage < -5 else "stable"
                                )
                            ),
                        }

        return growth

    def _analyze_communication_style(self, df: pd.DataFrame) -> Dict:
        """Analyze personal communication style and preferences."""
        style = {}

        # Punctuation usage
        exclamation_count = df["text"].str.count("!").sum()
        question_count = df["text"].str.count(r"\?").sum()
        total_messages = len(df)

        style["punctuation_style"] = {
            "exclamation_percentage": round(
                (exclamation_count / total_messages) * 100, 1
            ),
            "question_percentage": round((question_count / total_messages) * 100, 1),
            "enthusiastic_communicator": exclamation_count > question_count,
        }

        # Emoji usage (basic detection)
        emoji_pattern = r"[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF]"
        emoji_count = df["text"].str.count(emoji_pattern).sum()

        style["emoji_usage"] = {
            "total_emojis": int(emoji_count),
            "emoji_percentage": round((emoji_count / total_messages) * 100, 1),
            "emoji_lover": emoji_count > total_messages * 0.3,
        }

        # Capitalization patterns
        caps_messages = df["text"].str.count(r"[A-Z]{2,}").sum()
        style["capitalization"] = {
            "caps_usage_percentage": round((caps_messages / total_messages) * 100, 1),
            "frequent_caps_user": caps_messages > total_messages * 0.1,
        }

        return style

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

        # Total messages
        total = insights.get("total_messages", 0)
        shareable.append(f"💬 Sent {total:,} messages this year!")

        # Vocabulary insights
        vocab = insights.get("vocabulary_insights", {})
        if "unique_words" in vocab:
            unique_words = vocab["unique_words"]
            shareable.append(f"📝 My vocabulary: {unique_words:,} unique words!")

        # Sentiment insights
        sentiment = insights.get("sentiment_analysis", {})
        if "overall_sentiment" in sentiment:
            positive_pct = sentiment["overall_sentiment"].get("positive_percentage", 0)
            if positive_pct > 60:
                shareable.append(
                    f"😊 Spread positivity with {positive_pct}% positive messages!"
                )

        # Communication patterns
        patterns = insights.get("communication_patterns", {})
        if "message_length" in patterns:
            avg_words = patterns["message_length"].get("average_words", 0)
            if avg_words > 10:
                shareable.append(
                    f"📖 Average message length: {avg_words} words - I have a lot to say!"
                )
            else:
                shareable.append(
                    f"⚡ Keep it short and sweet - {avg_words} words per message!"
                )

        # Temporal patterns
        temporal = insights.get("temporal_patterns", {})
        if "communication_style" in temporal:
            comm_style = temporal["communication_style"]
            if comm_style.get("is_night_owl"):
                night_pct = comm_style.get("night_owl_percentage", 0)
                shareable.append(
                    f"🦉 Night owl confirmed - {night_pct}% of messages sent after 10 PM!"
                )
            else:
                early_pct = comm_style.get("early_bird_percentage", 0)
                shareable.append(
                    f"🐦 Early bird - {early_pct}% of messages sent before 6 AM!"
                )

        return shareable
