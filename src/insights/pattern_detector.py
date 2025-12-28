"""
Pattern Detector for Digital Life Wrapped
Detects patterns and correlations across different data types
"""

from datetime import datetime, timedelta
from collections import defaultdict, Counter
from typing import Dict, List, Union
import pandas as pd
import numpy as np
from scipy.stats import pearsonr


class PatternDetector:
    """Detects patterns, correlations, and trends across all data sources."""

    def __init__(self):
        self.pattern_types = {
            "temporal": self._detect_seasonal_insights,
            "behavioral": self._detect_habit_patterns,
            "seasonal": self._detect_seasonal_insights,
            "correlation": self._detect_correlation_insights,
            "lifecycle": self._detect_life_events,
        }

    def detect_all_patterns(self, all_data: Dict[str, Union[List, Dict]]) -> Dict:
        """Detect patterns across all available data sources."""
        patterns = {}

        # Combine all available data sources
        photos_data = all_data.get("photos", [])
        messages_data = all_data.get("messages", [])
        documents_data = all_data.get("documents", [])
        location_data = all_data.get("locations", [])

        # Create unified timeline
        unified_timeline = self._create_unified_timeline(
            photos_data, messages_data, documents_data, location_data
        )

        patterns["timeline_patterns"] = self._analyze_unified_timeline(unified_timeline)
        patterns["activity_patterns"] = self._detect_activity_patterns(all_data)
        patterns["productivity_patterns"] = self._detect_productivity_patterns(all_data)
        patterns["social_patterns"] = self._detect_social_patterns(all_data)
        patterns["mobility_patterns"] = self._detect_mobility_patterns(all_data)
        patterns["creative_patterns"] = self._detect_creative_patterns(all_data)
        patterns["seasonal_insights"] = self._detect_seasonal_insights(all_data)
        patterns["correlation_insights"] = self._detect_correlation_insights(all_data)
        patterns["habit_formation"] = self._detect_habit_patterns(all_data)
        patterns["life_events"] = self._detect_life_events(unified_timeline)

        return patterns

    def _create_unified_timeline(
        self, photos: List, messages: List, documents: List, locations: List
    ) -> List[Dict]:
        """Create a unified timeline from all data sources."""
        timeline_events = []

        # Process photos
        for photo in photos:
            if photo.get("datetime_taken"):
                timeline_events.append(
                    {
                        "timestamp": photo["datetime_taken"],
                        "type": "photo",
                        "data": photo,
                        "location": photo.get("location_data", {}),
                    }
                )

        # Process messages
        for message in messages:
            if message.get("timestamp"):
                timeline_events.append(
                    {
                        "timestamp": message["timestamp"],
                        "type": "message",
                        "data": message,
                        "text_length": len(message.get("text", "")),
                    }
                )

        # Process documents
        for document in documents:
            if document.get("created_date"):
                timeline_events.append(
                    {
                        "timestamp": document["created_date"],
                        "type": "document_created",
                        "data": document,
                        "word_count": document.get("word_count", 0),
                    }
                )

            if document.get("modified_date") and document.get(
                "modified_date"
            ) != document.get("created_date"):
                timeline_events.append(
                    {
                        "timestamp": document["modified_date"],
                        "type": "document_modified",
                        "data": document,
                        "word_count": document.get("word_count", 0),
                    }
                )

        # Process locations
        for location in locations:
            if location.get("timestamp"):
                timeline_events.append(
                    {
                        "timestamp": location["timestamp"],
                        "type": "location",
                        "data": location,
                        "coordinates": (
                            location.get("latitude"),
                            location.get("longitude"),
                        ),
                    }
                )

        # Sort by timestamp
        timeline_events.sort(
            key=lambda x: (
                pd.to_datetime(x["timestamp"]) if x["timestamp"] else datetime.min
            )
        )

        return timeline_events

    def _analyze_unified_timeline(self, timeline: List[Dict]) -> Dict:
        """Analyze patterns in the unified timeline."""
        if not timeline:
            return {}

        timeline_patterns = {}

        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(timeline)
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df = df[df["timestamp"].notna()]

        if df.empty:
            return {}

        # Activity by hour
        df["hour"] = df["timestamp"].dt.hour
        hourly_activity = df["hour"].value_counts().sort_index()

        timeline_patterns["peak_activity_hours"] = {
            "most_active_hour": int(hourly_activity.idxmax()),
            "least_active_hour": int(hourly_activity.idxmin()),
            "peak_activity_period": self._get_period_name(hourly_activity.idxmax()),
        }

        # Activity by day of week
        df["day_of_week"] = df["timestamp"].dt.day_name()
        daily_activity = df["day_of_week"].value_counts()

        timeline_patterns["weekly_activity"] = {
            "most_active_day": daily_activity.index[0],
            "least_active_day": daily_activity.index[-1],
            "weekend_vs_weekday": self._analyze_weekend_vs_weekday(df),
        }

        # Monthly activity trends
        df["month"] = df["timestamp"].dt.to_period("M")
        monthly_activity = df["month"].value_counts().sort_index()

        if len(monthly_activity) > 1:
            timeline_patterns["monthly_trends"] = {
                "most_active_month": str(monthly_activity.idxmax()),
                "least_active_month": str(monthly_activity.idxmin()),
                "activity_growth": self._calculate_activity_growth(monthly_activity),
            }

        # Activity type distribution
        type_distribution = df["type"].value_counts()
        timeline_patterns["activity_breakdown"] = {
            activity_type: {
                "count": int(count),
                "percentage": round((count / len(df)) * 100, 1),
            }
            for activity_type, count in type_distribution.items()
        }

        return timeline_patterns

    def _detect_activity_patterns(self, all_data: Dict) -> Dict:
        """Detect overall activity and productivity patterns."""
        activity_patterns = {}

        # Analyze burst patterns
        photos = all_data.get("photos", [])
        messages = all_data.get("messages", [])

        if photos:
            photo_bursts = self._detect_burst_patterns(
                photos, "datetime_taken", "photo_burst"
            )
            activity_patterns["photo_bursts"] = photo_bursts

        if messages:
            message_bursts = self._detect_burst_patterns(
                messages, "timestamp", "message_burst"
            )
            activity_patterns["message_bursts"] = message_bursts

        # Digital vs analog activity balance
        digital_activity = len(messages) + len(all_data.get("documents", []))
        physical_activity = len(photos) + len(all_data.get("locations", []))

        activity_patterns["digital_analog_balance"] = {
            "digital_activity": digital_activity,
            "physical_activity": physical_activity,
            "balance_ratio": round(digital_activity / max(physical_activity, 1), 2),
            "preference": (
                "Digital"
                if digital_activity > physical_activity * 1.5
                else (
                    "Physical"
                    if physical_activity > digital_activity * 1.5
                    else "Balanced"
                )
            ),
        }

        return activity_patterns

    def _detect_productivity_patterns(self, all_data: Dict) -> Dict:
        """Detect productivity patterns across documents and communication."""
        productivity = {}

        documents = all_data.get("documents", [])
        messages = all_data.get("messages", [])

        if documents:
            # Document creation patterns
            doc_timeline = []
            for doc in documents:
                if doc.get("created_date"):
                    doc_timeline.append(
                        {
                            "date": pd.to_datetime(doc["created_date"]),
                            "word_count": doc.get("word_count", 0),
                            "type": doc.get("file_extension", "").lower(),
                        }
                    )

            if doc_timeline:
                doc_df = pd.DataFrame(doc_timeline)
                doc_df["hour"] = doc_df["date"].dt.hour
                doc_df["day_of_week"] = doc_df["date"].dt.day_name()

                # Peak productivity hours
                hourly_words = doc_df.groupby("hour")["word_count"].sum()
                peak_hour = hourly_words.idxmax() if not hourly_words.empty else None

                productivity["document_productivity"] = {
                    "peak_writing_hour": (
                        int(peak_hour) if peak_hour is not None else None
                    ),
                    "total_words_written": int(doc_df["word_count"].sum()),
                    "average_words_per_document": round(doc_df["word_count"].mean(), 1),
                    "most_productive_day": doc_df.groupby("day_of_week")["word_count"]
                    .sum()
                    .idxmax(),
                }

                # Writing consistency
                daily_words = doc_df.groupby(doc_df["date"].dt.date)["word_count"].sum()
                productivity["writing_consistency"] = {
                    "writing_days": len(daily_words[daily_words > 0]),
                    "average_daily_words": round(daily_words.mean(), 1),
                    "max_daily_words": int(daily_words.max()),
                    "consistency_score": (
                        round(1 - (daily_words.std() / daily_words.mean()), 2)
                        if daily_words.mean() > 0
                        else 0
                    ),
                }

        # Communication productivity
        if messages:
            msg_timeline = []
            for msg in messages:
                if msg.get("timestamp"):
                    msg_timeline.append(
                        {
                            "date": pd.to_datetime(msg["timestamp"]),
                            "word_count": len(msg.get("text", "").split()),
                            "char_count": len(msg.get("text", "")),
                        }
                    )

            if msg_timeline:
                msg_df = pd.DataFrame(msg_timeline)
                msg_df["hour"] = msg_df["date"].dt.hour

                productivity["communication_productivity"] = {
                    "peak_communication_hour": int(
                        msg_df.groupby("hour")["word_count"].sum().idxmax()
                    ),
                    "total_communication_words": int(msg_df["word_count"].sum()),
                    "average_message_length": round(msg_df["word_count"].mean(), 1),
                }

        return productivity

    def _detect_social_patterns(self, all_data: Dict) -> Dict:
        """Detect social interaction and communication patterns."""
        social_patterns = {}

        messages = all_data.get("messages", [])
        photos = all_data.get("photos", [])

        if messages:
            # Communication frequency patterns
            msg_timeline = []
            conversation_partners = Counter()

            for msg in messages:
                if msg.get("timestamp") and msg.get("sender"):
                    msg_timeline.append(
                        {
                            "date": pd.to_datetime(msg["timestamp"]),
                            "sender": msg["sender"],
                            "text_length": len(msg.get("text", "")),
                        }
                    )
                    conversation_partners[msg["sender"]] += 1

            if msg_timeline:
                msg_df = pd.DataFrame(msg_timeline)

                # Social activity by time
                msg_df["hour"] = msg_df["date"].dt.hour
                social_hours = (
                    msg_df[msg_df["sender"] != "Me"]["hour"].value_counts().sort_index()
                )

                social_patterns["communication_patterns"] = {
                    "most_social_hour": (
                        int(social_hours.idxmax()) if not social_hours.empty else None
                    ),
                    "total_conversations": len(conversation_partners),
                    "top_conversation_partner": (
                        conversation_partners.most_common(2)[1]
                        if len(conversation_partners.most_common(2)) > 1
                        else None
                    ),
                }

                # Social vs personal communication ratio
                outgoing_msgs = len(msg_df[msg_df["sender"] == "Me"])
                incoming_msgs = len(msg_df[msg_df["sender"] != "Me"])

                social_patterns["communication_balance"] = {
                    "outgoing_messages": outgoing_msgs,
                    "incoming_messages": incoming_msgs,
                    "talkativeness_ratio": round(
                        outgoing_msgs / max(incoming_msgs, 1), 2
                    ),
                }

        # Photo social analysis
        if photos:
            photos_with_location = [
                p for p in photos if p.get("location_data", {}).get("latitude")
            ]
            social_patterns["photography_social_indicators"] = {
                "photos_with_location": len(photos_with_location),
                "location_sharing_percentage": (
                    round(len(photos_with_location) / len(photos) * 100, 1)
                    if photos
                    else 0
                ),
            }

        return social_patterns

    def _detect_mobility_patterns(self, all_data: Dict) -> Dict:
        """Detect mobility and movement patterns."""
        mobility_patterns = {}

        locations = all_data.get("locations", [])
        photos = all_data.get("photos", [])

        if locations:
            # Movement frequency
            location_timeline = []
            for loc in locations:
                if loc.get("timestamp"):
                    location_timeline.append(
                        {
                            "date": pd.to_datetime(loc["timestamp"]),
                            "lat": loc.get("latitude"),
                            "lon": loc.get("longitude"),
                        }
                    )

            if location_timeline:
                loc_df = pd.DataFrame(location_timeline)
                loc_df["hour"] = loc_df["date"].dt.hour
                loc_df["day_of_week"] = loc_df["date"].dt.day_name()

                mobility_patterns["movement_timing"] = {
                    "most_mobile_hour": int(loc_df["hour"].value_counts().idxmax()),
                    "most_mobile_day": loc_df["day_of_week"].value_counts().index[0],
                    "total_location_points": len(loc_df),
                }

        # Photo location patterns
        if photos:
            photos_with_coords = []
            for photo in photos:
                location_data = photo.get("location_data", {})
                if location_data.get("latitude") and photo.get("datetime_taken"):
                    photos_with_coords.append(
                        {
                            "date": pd.to_datetime(photo["datetime_taken"]),
                            "lat": location_data["latitude"],
                            "lon": location_data["longitude"],
                        }
                    )

            if photos_with_coords:
                photo_loc_df = pd.DataFrame(photos_with_coords)
                mobility_patterns["photography_mobility"] = {
                    "geotagged_photos": len(photo_loc_df),
                    "photography_range": self._calculate_geographic_spread(
                        photo_loc_df
                    ),
                }

        return mobility_patterns

    def _detect_creative_patterns(self, all_data: Dict) -> Dict:
        """Detect creative output and expression patterns."""
        creative_patterns = {}

        photos = all_data.get("photos", [])
        documents = all_data.get("documents", [])

        # Photography creativity
        if photos:
            photo_timeline = []
            camera_usage = Counter()

            for photo in photos:
                if photo.get("datetime_taken"):
                    photo_timeline.append(
                        {
                            "date": pd.to_datetime(photo["datetime_taken"]),
                            "camera": photo.get("camera_info", {}).get(
                                "model", "Unknown"
                            ),
                        }
                    )
                    camera_info = photo.get("camera_info", {})
                    if camera_info:
                        camera_model = f"{camera_info.get('make', '')} {camera_info.get('model', '')}".strip()
                        if camera_model and camera_model != " ":
                            camera_usage[camera_model] += 1

            if photo_timeline:
                photo_df = pd.DataFrame(photo_timeline)
                photo_df["month"] = photo_df["date"].dt.to_period("M")

                monthly_photos = photo_df["month"].value_counts().sort_index()

                creative_patterns["photography_creativity"] = {
                    "total_photos": len(photos),
                    "peak_photography_month": (
                        str(monthly_photos.idxmax())
                        if not monthly_photos.empty
                        else None
                    ),
                    "photography_consistency": len(monthly_photos[monthly_photos > 0])
                    / 12,
                    "camera_diversity": len(camera_usage),
                }

        # Writing creativity
        if documents:
            doc_timeline = []
            file_types = Counter()

            for doc in documents:
                if doc.get("created_date"):
                    doc_timeline.append(
                        {
                            "date": pd.to_datetime(doc["created_date"]),
                            "words": doc.get("word_count", 0),
                            "type": doc.get("file_extension", "").lower(),
                        }
                    )
                    file_types[doc.get("file_extension", "").lower()] += 1

            if doc_timeline:
                doc_df = pd.DataFrame(doc_timeline)

                creative_patterns["writing_creativity"] = {
                    "total_documents": len(documents),
                    "total_words": int(doc_df["words"].sum()),
                    "format_diversity": len(file_types),
                    "average_document_length": round(doc_df["words"].mean(), 1),
                }

        return creative_patterns

    def _detect_seasonal_insights(self, all_data: Dict) -> Dict:
        """Detect seasonal patterns across all data types."""
        seasonal = {}

        # Combine all timestamped data
        all_timestamps = []

        for data_type, data_list in all_data.items():
            for item in data_list:
                timestamp = None
                if data_type == "photos":
                    timestamp = item.get("datetime_taken")
                elif data_type == "messages":
                    timestamp = item.get("timestamp")
                elif data_type == "documents":
                    timestamp = item.get("created_date")
                elif data_type == "locations":
                    timestamp = item.get("timestamp")

                if timestamp:
                    all_timestamps.append(
                        {
                            "date": pd.to_datetime(timestamp),
                            "type": data_type,
                            "data": item,
                        }
                    )

        if all_timestamps:
            timeline_df = pd.DataFrame(all_timestamps)
            timeline_df["month"] = timeline_df["date"].dt.month
            timeline_df["season"] = timeline_df["month"].map(self._get_season)

            # Seasonal activity distribution
            seasonal_activity = timeline_df["season"].value_counts()

            seasonal["seasonal_distribution"] = {}
            for season in seasonal_activity.index:
                count = seasonal_activity[season]
                seasonal["seasonal_distribution"][season] = {
                    "activity_count": int(count),
                    "percentage": round((count / len(timeline_df)) * 100, 1),
                }

            seasonal["most_active_season"] = seasonal_activity.index[0]

            # Seasonal preferences by data type
            seasonal["seasonal_preferences"] = {}
            for data_type in timeline_df["type"].unique():
                type_data = timeline_df[timeline_df["type"] == data_type]
                if not type_data.empty:
                    type_seasonal = type_data["season"].value_counts()
                    seasonal["seasonal_preferences"][data_type] = {
                        "preferred_season": type_seasonal.index[0],
                        "activity_in_preferred_season": int(type_seasonal.iloc[0]),
                    }

        return seasonal

    def _detect_correlation_insights(self, all_data: Dict) -> Dict:
        """Detect correlations between different data types."""
        correlations = {}

        # Create daily activity counts for each data type
        daily_activities = defaultdict(lambda: defaultdict(int))

        for data_type, data_list in all_data.items():
            for item in data_list:
                timestamp = None
                if data_type == "photos":
                    timestamp = item.get("datetime_taken")
                elif data_type == "messages":
                    timestamp = item.get("timestamp")
                elif data_type == "documents":
                    timestamp = item.get("created_date")
                elif data_type == "locations":
                    timestamp = item.get("timestamp")

                if timestamp:
                    try:
                        date = pd.to_datetime(timestamp).date()
                        daily_activities[date][data_type] += 1
                    except Exception as e:
                        print(f"EXCEPTION ({type(e)}) - {e}")

        if daily_activities:
            # Create correlation matrix
            dates = sorted(daily_activities.keys())
            data_types = ["photos", "messages", "documents", "locations"]

            correlation_data = {}
            for data_type in data_types:
                correlation_data[data_type] = [
                    daily_activities[date][data_type] for date in dates
                ]

            correlations["activity_correlations"] = {}

            # Calculate pairwise correlations
            for i, type1 in enumerate(data_types):
                for type2 in data_types[i + 1 :]:
                    if len(correlation_data[type1]) > 10:  # Need enough data
                        try:
                            corr, p_value = pearsonr(
                                correlation_data[type1], correlation_data[type2]
                            )
                            if abs(corr) > 0.3:  # Only report significant correlations
                                correlations["activity_correlations"][
                                    f"{type1}_vs_{type2}"
                                ] = {
                                    "correlation": round(corr, 3),
                                    "strength": (
                                        "Strong"
                                        if abs(corr) > 0.7
                                        else "Moderate" if abs(corr) > 0.5 else "Weak"
                                    ),
                                    "direction": "Positive" if corr > 0 else "Negative",
                                }
                        except Exception as e:
                            print(f"EXCEPTION ({type(e)}) - {e}")

        return correlations

    def _detect_habit_patterns(self, all_data: Dict) -> Dict:
        """Detect habit formation and consistency patterns."""
        habits = {}

        # Analyze consistency of different activities
        for data_type, data_list in all_data.items():
            if not data_list:
                continue

            timestamps = []
            for item in data_list:
                timestamp = None
                if data_type == "photos":
                    timestamp = item.get("datetime_taken")
                elif data_type == "messages":
                    timestamp = item.get("timestamp")
                elif data_type == "documents":
                    timestamp = item.get("created_date")
                elif data_type == "locations":
                    timestamp = item.get("timestamp")

                if timestamp:
                    try:
                        timestamps.append(pd.to_datetime(timestamp))
                    except Exception as e:
                        print(f"EXCEPTION ({type(e)}) - {e}")

            if len(timestamps) > 30:  # Need enough data for habit analysis
                # Calculate activity consistency
                timestamps.sort()
                daily_counts = pd.Series(timestamps).dt.date.value_counts()

                habits[f"{data_type}_habits"] = {
                    "active_days": len(daily_counts),
                    "total_days_possible": 365,
                    "consistency_percentage": round((len(daily_counts) / 365) * 100, 1),
                    "average_daily_activity": round(daily_counts.mean(), 1),
                    "habit_strength": (
                        "Strong"
                        if len(daily_counts) > 250
                        else "Moderate" if len(daily_counts) > 100 else "Developing"
                    ),
                }

        return habits

    def _detect_life_events(self, timeline: List[Dict]) -> Dict:
        """Detect potential life events based on activity spikes or changes."""
        life_events = {}

        if not timeline:
            return life_events

        # Convert to DataFrame
        df = pd.DataFrame(timeline)
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df = df[df["timestamp"].notna()]

        if len(df) < 50:  # Need enough data
            return life_events

        # Group by week and count activities
        df["week"] = df["timestamp"].dt.to_period("W")
        weekly_activity = df["week"].value_counts().sort_index()

        # Detect significant spikes
        mean_activity = weekly_activity.mean()
        std_activity = weekly_activity.std()
        threshold = mean_activity + (2 * std_activity)

        spike_weeks = weekly_activity[weekly_activity > threshold]

        if not spike_weeks.empty:
            life_events["activity_spikes"] = []
            for week, activity_count in spike_weeks.items():
                week_data = df[df["week"] == week]
                activity_breakdown = week_data["type"].value_counts().to_dict()

                life_events["activity_spikes"].append(
                    {
                        "week": str(week),
                        "activity_count": int(activity_count),
                        "activity_breakdown": activity_breakdown,
                        "spike_magnitude": round(
                            (activity_count - mean_activity) / std_activity, 1
                        ),
                    }
                )

        # Detect activity droughts (low activity periods)
        drought_threshold = max(1, mean_activity - (1.5 * std_activity))
        drought_weeks = weekly_activity[weekly_activity < drought_threshold]

        if not drought_weeks.empty:
            life_events["quiet_periods"] = []
            for week, activity_count in drought_weeks.items():
                life_events["quiet_periods"].append(
                    {
                        "week": str(week),
                        "activity_count": int(activity_count),
                        "quietness_level": round(
                            (mean_activity - activity_count) / std_activity, 1
                        ),
                    }
                )

        return life_events

    def _detect_burst_patterns(
        self, data: List[Dict], timestamp_field: str, pattern_name: str
    ) -> Dict:
        """Detect burst patterns in activity."""
        if not data:
            return {}

        timestamps = []
        for item in data:
            if item.get(timestamp_field):
                try:
                    timestamps.append(pd.to_datetime(item[timestamp_field]))
                except Exception as e:
                    print(f"EXCEPTION ({type(e)}) - {e}")

        if len(timestamps) < 10:
            return {}

        timestamps.sort()

        # Find periods of high activity (bursts)
        bursts = []
        current_burst = []
        burst_threshold = timedelta(
            hours=2
        )  # Activities within 2 hours are considered a burst

        for i, timestamp in enumerate(timestamps):
            if current_burst and timestamp - current_burst[-1] > burst_threshold:
                if (
                    len(current_burst) >= 3
                ):  # At least 3 activities to be considered a burst
                    bursts.append(current_burst)
                current_burst = [timestamp]
            else:
                current_burst.append(timestamp)

        # Add the last burst if it qualifies
        if len(current_burst) >= 3:
            bursts.append(current_burst)

        burst_info = {
            "total_bursts": len(bursts),
            "average_burst_size": (
                round(np.mean([len(burst) for burst in bursts]), 1) if bursts else 0
            ),
            "longest_burst": max([len(burst) for burst in bursts]) if bursts else 0,
        }

        return burst_info

    def _analyze_weekend_vs_weekday(self, df: pd.DataFrame) -> Dict:
        """Analyze weekend vs weekday activity patterns."""
        df["is_weekend"] = df["timestamp"].dt.dayofweek >= 5

        weekend_activity = len(df[df["is_weekend"]])
        weekday_activity = len(df[~df["is_weekend"]])

        total_activity = weekend_activity + weekday_activity

        return {
            "weekend_activity": weekend_activity,
            "weekday_activity": weekday_activity,
            "weekend_percentage": (
                round((weekend_activity / total_activity) * 100, 1)
                if total_activity > 0
                else 0
            ),
            "preference": (
                "Weekend" if weekend_activity > weekday_activity * 0.4 else "Weekday"
            ),  # Adjusted for 2:5 ratio
        }

    def _calculate_activity_growth(self, monthly_activity: pd.Series) -> Dict:
        """Calculate activity growth trends."""
        if len(monthly_activity) < 2:
            return {}

        # Calculate month-over-month growth
        growth_rates = []
        for i in range(1, len(monthly_activity)):
            prev_value = monthly_activity.iloc[i - 1]
            curr_value = monthly_activity.iloc[i]

            if prev_value > 0:
                growth_rate = ((curr_value - prev_value) / prev_value) * 100
                growth_rates.append(growth_rate)

        if growth_rates:
            avg_growth = np.mean(growth_rates)
            return {
                "average_monthly_growth": round(avg_growth, 1),
                "growth_trend": (
                    "Increasing"
                    if avg_growth > 5
                    else "Decreasing" if avg_growth < -5 else "Stable"
                ),
            }

        return {}

    def _calculate_geographic_spread(self, location_df: pd.DataFrame) -> Dict:
        """Calculate geographic spread of activities."""
        if location_df.empty:
            return {}

        lat_range = location_df["lat"].max() - location_df["lat"].min()
        lon_range = location_df["lon"].max() - location_df["lon"].min()

        return {
            "latitude_span": round(lat_range, 4),
            "longitude_span": round(lon_range, 4),
            "geographic_diversity": round(
                (lat_range + lon_range) * 100, 2
            ),  # Simple diversity metric
        }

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

    def _get_season(self, month: int) -> str:
        """Convert month number to season."""
        if month in [12, 1, 2]:
            return "winter"
        elif month in [3, 4, 5]:
            return "spring"
        elif month in [6, 7, 8]:
            return "summer"
        else:
            return "fall"

    def generate_pattern_insights(self, patterns: Dict) -> List[str]:
        """Generate human-readable insights from detected patterns."""
        insights = []

        # Timeline patterns
        timeline = patterns.get("timeline_patterns", {})
        if "peak_activity_hours" in timeline:
            peak_hour = timeline["peak_activity_hours"].get("most_active_hour")
            peak_period = timeline["peak_activity_hours"].get("peak_activity_period")
            if peak_hour is not None:
                insights.append(
                    f"🕐 You're most active at {peak_hour}:00 during the {peak_period}"
                )

        # Seasonal insights
        seasonal = patterns.get("seasonal_insights", {})
        most_active_season = seasonal.get("most_active_season")
        if most_active_season:
            insights.append(
                f"🌟 {most_active_season.title()} is your most active season"
            )

        # Activity patterns
        activity = patterns.get("activity_patterns", {})
        balance = activity.get("digital_analog_balance", {})
        preference = balance.get("preference")
        if preference:
            insights.append(f"⚖️ You lean toward {preference.lower()} activities")

        # Productivity patterns
        productivity = patterns.get("productivity_patterns", {})
        doc_prod = productivity.get("document_productivity", {})
        peak_writing = doc_prod.get("peak_writing_hour")
        if peak_writing is not None:
            insights.append(f"✍️ Your peak writing hour is {peak_writing}:00")

        # Habit formation
        habits = patterns.get("habit_formation", {})
        for habit_type, habit_data in habits.items():
            strength = habit_data.get("habit_strength")
            if strength == "Strong":
                activity_name = habit_type.replace("_habits", "").replace("_", " ")
                insights.append(f"🎯 You've developed a strong {activity_name} habit")

        return insights
