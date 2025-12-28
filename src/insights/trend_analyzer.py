"""
Trend Analyzer for Digital Life Wrapped
Analyzes trends and changes over time across all data sources
"""

from datetime import datetime
from collections import Counter
from typing import Dict, List, Union
import pandas as pd
import numpy as np
from scipy import stats
import warnings

warnings.filterwarnings("ignore")


class TrendAnalyzer:
    """Analyzes trends and temporal changes across all data sources."""

    def __init__(self):
        self.trend_types = [
            "volume_trends",
            "behavioral_trends",
            "seasonal_trends",
            "growth_trends",
            "change_point_detection",
            "cyclical_patterns",
        ]

    def analyze_all_trends(self, all_data: Dict[str, Union[List, Dict]]) -> Dict:
        """Analyze trends across all available data sources."""
        trends = {}

        # Create unified time series for each data type
        time_series = self._create_time_series(all_data)

        trends["volume_trends"] = self._analyze_volume_trends(time_series)
        trends["growth_analysis"] = self._analyze_growth_patterns(time_series)
        trends["seasonal_trends"] = self._analyze_seasonal_trends(time_series)
        trends["behavioral_evolution"] = self._analyze_behavioral_evolution(all_data)
        trends["change_points"] = self._detect_change_points(time_series)
        trends["momentum_analysis"] = self._analyze_momentum(time_series)
        trends["trend_comparisons"] = self._compare_data_type_trends(time_series)
        trends["future_projections"] = self._project_future_trends(time_series)
        trends["year_over_year"] = self._analyze_year_progression(time_series)
        trends["trend_insights"] = self._generate_trend_insights(trends)

        return trends

    def _create_time_series(self, all_data: Dict) -> Dict[str, pd.DataFrame]:
        """Create time series for each data type."""
        time_series = {}

        data_type_mapping = {
            "photos": "datetime_taken",
            "messages": "timestamp",
            "documents": "created_date",
            "locations": "timestamp",
        }

        for data_type, timestamp_field in data_type_mapping.items():
            data_list = all_data.get(data_type, [])
            if not data_list:
                continue

            # Extract timestamps and create daily counts
            timestamps = []
            additional_metrics = []

            for item in data_list:
                timestamp = item.get(timestamp_field)
                if timestamp:
                    try:
                        dt = pd.to_datetime(timestamp)
                        timestamps.append(dt)

                        # Extract additional metrics based on data type
                        if data_type == "photos":
                            additional_metrics.append(
                                {
                                    "has_location": bool(
                                        item.get("location_data", {}).get("latitude")
                                    ),
                                    "file_size": item.get("file_size", 0),
                                }
                            )
                        elif data_type == "messages":
                            additional_metrics.append(
                                {
                                    "word_count": len(item.get("text", "").split()),
                                    "char_count": len(item.get("text", "")),
                                }
                            )
                        elif data_type == "documents":
                            additional_metrics.append(
                                {
                                    "word_count": item.get("word_count", 0),
                                    "file_size": item.get("file_size", 0),
                                }
                            )
                        elif data_type == "locations":
                            additional_metrics.append(
                                {
                                    "has_activity": bool(item.get("activity_type")),
                                    "accuracy": item.get("accuracy", 0),
                                }
                            )
                    except Exception:
                        continue

            if timestamps:
                # Create DataFrame with daily aggregations
                df = pd.DataFrame(
                    {"timestamp": timestamps, "metrics": additional_metrics}
                )

                df["date"] = df["timestamp"].dt.date
                daily_data = []

                # Aggregate by day
                for date, group in df.groupby("date"):
                    day_data = {
                        "date": pd.Timestamp(date),
                        "count": len(group),
                        "day_of_week": pd.Timestamp(date).day_name(),
                        "month": pd.Timestamp(date).month,
                        "week_of_year": pd.Timestamp(date).isocalendar()[1],
                    }

                    # Add data type specific aggregations
                    if data_type in ["messages", "documents"]:
                        day_data["total_words"] = sum(
                            m["word_count"] for m in group["metrics"]
                        )
                        day_data["avg_words"] = (
                            day_data["total_words"] / len(group)
                            if group["metrics"].iloc[0]
                            else 0
                        )

                    if data_type == "photos":
                        day_data["photos_with_location"] = sum(
                            m["has_location"] for m in group["metrics"]
                        )
                        day_data["location_percentage"] = (
                            day_data["photos_with_location"] / len(group) * 100
                        )

                    daily_data.append(day_data)

                time_series[data_type] = (
                    pd.DataFrame(daily_data).set_index("date").sort_index()
                )

        return time_series

    def _analyze_volume_trends(self, time_series: Dict[str, pd.DataFrame]) -> Dict:
        """Analyze volume trends for each data type."""
        volume_trends = {}

        for data_type, df in time_series.items():
            if df.empty:
                continue

            # Calculate weekly and monthly volumes
            df["week"] = df.index.to_period("W")
            df["month"] = df.index.to_period("M")

            weekly_volumes = df.groupby("week")["count"].sum()
            monthly_volumes = df.groupby("month")["count"].sum()

            # Calculate trend direction using linear regression
            if len(weekly_volumes) > 4:
                x = np.arange(len(weekly_volumes))
                slope, intercept, r_value, p_value, std_err = stats.linregress(
                    x, weekly_volumes.values
                )

                trend_direction = (
                    "Increasing"
                    if slope > 0 and p_value < 0.1
                    else "Decreasing" if slope < 0 and p_value < 0.1 else "Stable"
                )

                volume_trends[data_type] = {
                    "total_volume": int(df["count"].sum()),
                    "peak_week": {
                        "week": str(weekly_volumes.idxmax()),
                        "count": int(weekly_volumes.max()),
                    },
                    "peak_month": {
                        "month": str(monthly_volumes.idxmax()),
                        "count": int(monthly_volumes.max()),
                    },
                    "trend_direction": trend_direction,
                    "trend_strength": abs(r_value),
                    "weekly_average": round(weekly_volumes.mean(), 1),
                    "monthly_average": round(monthly_volumes.mean(), 1),
                    "volatility": (
                        round(weekly_volumes.std() / weekly_volumes.mean(), 2)
                        if weekly_volumes.mean() > 0
                        else 0
                    ),
                }

        return volume_trends

    def _analyze_growth_patterns(self, time_series: Dict[str, pd.DataFrame]) -> Dict:
        """Analyze growth patterns and rates."""
        growth_analysis = {}

        for data_type, df in time_series.items():
            if df.empty or len(df) < 8:  # Need enough data
                continue

            # Calculate cumulative counts
            df["cumulative"] = df["count"].cumsum()

            # Calculate week-over-week growth
            df["week"] = df.index.to_period("W")
            weekly_totals = df.groupby("week")["count"].sum()

            if len(weekly_totals) > 4:
                weekly_growth = weekly_totals.pct_change().fillna(0) * 100

                # Find growth acceleration/deceleration periods
                growth_acceleration = weekly_growth.diff()

                growth_analysis[data_type] = {
                    "average_weekly_growth": round(weekly_growth.mean(), 1),
                    "max_weekly_growth": round(weekly_growth.max(), 1),
                    "min_weekly_growth": round(weekly_growth.min(), 1),
                    "growth_volatility": round(weekly_growth.std(), 1),
                    "accelerating_periods": int(
                        len(growth_acceleration[growth_acceleration > 5])
                    ),
                    "decelerating_periods": int(
                        len(growth_acceleration[growth_acceleration < -5])
                    ),
                    "total_growth": round(
                        (
                            (df["cumulative"].iloc[-1] - df["cumulative"].iloc[0])
                            / max(df["cumulative"].iloc[0], 1)
                        )
                        * 100,
                        1,
                    ),
                }

                # Identify growth phases
                if weekly_growth.mean() > 10:
                    growth_phase = "Rapid Growth"
                elif weekly_growth.mean() > 2:
                    growth_phase = "Steady Growth"
                elif weekly_growth.mean() > -2:
                    growth_phase = "Stable"
                else:
                    growth_phase = "Declining"

                growth_analysis[data_type]["growth_phase"] = growth_phase

        return growth_analysis

    def _analyze_seasonal_trends(self, time_series: Dict[str, pd.DataFrame]) -> Dict:
        """Analyze seasonal patterns and trends."""
        seasonal_trends = {}

        for data_type, df in time_series.items():
            if df.empty:
                continue

            # Map months to seasons
            season_mapping = {
                12: "Winter",
                1: "Winter",
                2: "Winter",
                3: "Spring",
                4: "Spring",
                5: "Spring",
                6: "Summer",
                7: "Summer",
                8: "Summer",
                9: "Fall",
                10: "Fall",
                11: "Fall",
            }

            df["season"] = df["month"].map(season_mapping)

            # Analyze seasonal patterns
            seasonal_totals = df.groupby("season")["count"].sum()
            # seasonal_averages = df.groupby("season")["count"].mean()

            # Analyze monthly trends
            monthly_totals = df.groupby("month")["count"].sum()

            # Check if we have data to analyze
            if len(seasonal_totals) == 0 or seasonal_totals.sum() == 0:
                seasonal_trends[data_type] = {
                    "peak_season": "No data",
                    "peak_season_total": 0,
                    "quiet_season": "No data",
                    "quiet_season_total": 0,
                    "seasonal_variation": 0.0,
                }
                continue

            seasonal_trends[data_type] = {
                "peak_season": seasonal_totals.idxmax(),
                "peak_season_total": int(seasonal_totals.max()),
                "quiet_season": seasonal_totals.idxmin(),
                "quiet_season_total": int(seasonal_totals.min()),
                "seasonal_variation": (
                    round(seasonal_totals.std() / seasonal_totals.mean(), 2)
                    if seasonal_totals.mean() > 0
                    else 0
                ),
                "peak_month": int(monthly_totals.idxmax()),
                "peak_month_name": pd.Timestamp(
                    datetime.now().year, monthly_totals.idxmax(), 1
                ).strftime("%B"),
                "peak_month_total": int(monthly_totals.max()),
                "seasonal_distribution": {
                    season: {
                        "total": int(total),
                        "percentage": round((total / seasonal_totals.sum()) * 100, 1),
                    }
                    for season, total in seasonal_totals.items()
                },
            }

        return seasonal_trends

    def _analyze_behavioral_evolution(self, all_data: Dict) -> Dict:
        """Analyze how behaviors and patterns evolved over time."""
        behavioral_evolution = {}

        # Analyze message behavior evolution
        messages = all_data.get("messages", [])
        if messages:
            msg_timeline = []
            for msg in messages:
                if msg.get("timestamp"):
                    try:
                        msg_timeline.append(
                            {
                                "date": pd.to_datetime(msg["timestamp"]),
                                "text_length": len(msg.get("text", "")),
                                "word_count": len(msg.get("text", "").split()),
                            }
                        )
                    except Exception as e:
                        print(f"EXCEPTION ({type(e)}) - {e}")

            if len(msg_timeline) > 50:
                msg_df = pd.DataFrame(msg_timeline)
                msg_df["month"] = msg_df["date"].dt.to_period("M")

                monthly_msg_stats = (
                    msg_df.groupby("month")
                    .agg({"text_length": "mean", "word_count": "mean"})
                    .round(1)
                )

                # Analyze evolution of message length
                if len(monthly_msg_stats) > 3:
                    early_months = monthly_msg_stats.head(3)
                    late_months = monthly_msg_stats.tail(3)

                    behavioral_evolution["messaging_evolution"] = {
                        "early_avg_message_length": round(
                            early_months["text_length"].mean(), 1
                        ),
                        "late_avg_message_length": round(
                            late_months["text_length"].mean(), 1
                        ),
                        "message_length_trend": (
                            "Longer"
                            if late_months["text_length"].mean()
                            > early_months["text_length"].mean() * 1.1
                            else (
                                "Shorter"
                                if late_months["text_length"].mean()
                                < early_months["text_length"].mean() * 0.9
                                else "Consistent"
                            )
                        ),
                        "early_avg_words": round(early_months["word_count"].mean(), 1),
                        "late_avg_words": round(late_months["word_count"].mean(), 1),
                    }

        # Analyze photo behavior evolution
        photos = all_data.get("photos", [])
        if photos:
            photo_timeline = []
            for photo in photos:
                if photo.get("datetime_taken"):
                    try:
                        photo_timeline.append(
                            {
                                "date": pd.to_datetime(photo["datetime_taken"]),
                                "has_location": bool(
                                    photo.get("location_data", {}).get("latitude")
                                ),
                                "file_size": photo.get("file_size", 0),
                            }
                        )
                    except Exception as e:
                        print(f"EXCEPTION ({type(e)}) - {e}")
                        continue

            if len(photo_timeline) > 20:
                photo_df = pd.DataFrame(photo_timeline)
                photo_df["month"] = photo_df["date"].dt.to_period("M")

                monthly_photo_stats = photo_df.groupby("month").agg(
                    {"has_location": "mean", "file_size": "mean"}
                )

                if len(monthly_photo_stats) > 3:
                    early_months = monthly_photo_stats.head(3)
                    late_months = monthly_photo_stats.tail(3)

                    behavioral_evolution["photography_evolution"] = {
                        "early_location_percentage": round(
                            early_months["has_location"].mean() * 100, 1
                        ),
                        "late_location_percentage": round(
                            late_months["has_location"].mean() * 100, 1
                        ),
                        "location_sharing_trend": (
                            "Increased"
                            if late_months["has_location"].mean()
                            > early_months["has_location"].mean() * 1.1
                            else (
                                "Decreased"
                                if late_months["has_location"].mean()
                                < early_months["has_location"].mean() * 0.9
                                else "Consistent"
                            )
                        ),
                    }

        return behavioral_evolution

    def _detect_change_points(self, time_series: Dict[str, pd.DataFrame]) -> Dict:
        """Detect significant change points in the data."""
        change_points = {}

        for data_type, df in time_series.items():
            if df.empty or len(df) < 14:  # Need enough data
                continue

            # Use simple change point detection based on rolling means
            window = min(7, len(df) // 4)  # 7-day window or quarter of data
            df["rolling_mean"] = df["count"].rolling(window=window, center=True).mean()

            # Calculate changes in rolling mean
            df["mean_change"] = df["rolling_mean"].diff().abs()

            # Find significant changes (above 2 standard deviations)
            if df["mean_change"].std() > 0:
                threshold = df["mean_change"].mean() + (2 * df["mean_change"].std())
                significant_changes = df[df["mean_change"] > threshold]

                if not significant_changes.empty:
                    change_points[data_type] = []
                    for date, row in significant_changes.iterrows():
                        change_points[data_type].append(
                            {
                                "date": date.strftime("%Y-%m-%d"),
                                "change_magnitude": round(row["mean_change"], 2),
                                "new_level": round(row["rolling_mean"], 2),
                                "change_type": (
                                    "Increase"
                                    if row["rolling_mean"]
                                    > df["rolling_mean"]
                                    .iloc[: list(df.index).index(date)]
                                    .mean()
                                    else "Decrease"
                                ),
                            }
                        )

        return change_points

    def _analyze_momentum(self, time_series: Dict[str, pd.DataFrame]) -> Dict:
        """Analyze momentum in activity levels."""
        momentum_analysis = {}

        for data_type, df in time_series.items():
            if df.empty or len(df) < 10:
                continue

            # Calculate momentum using moving averages
            short_ma = df["count"].rolling(window=3).mean()
            long_ma = df["count"].rolling(window=7).mean()

            # Current momentum
            current_momentum = short_ma.iloc[-1] - long_ma.iloc[-1]

            # Momentum direction over time
            momentum_changes = (short_ma - long_ma).diff()
            positive_momentum_days = len(momentum_changes[momentum_changes > 0])
            # negative_momentum_days = len(momentum_changes[momentum_changes < 0])

            momentum_analysis[data_type] = {
                "current_momentum": round(current_momentum, 2),
                "momentum_direction": (
                    "Positive"
                    if current_momentum > 0
                    else "Negative" if current_momentum < 0 else "Neutral"
                ),
                "positive_momentum_percentage": (
                    round((positive_momentum_days / len(momentum_changes)) * 100, 1)
                    if len(momentum_changes) > 0
                    else 0
                ),
                "momentum_strength": (
                    "Strong"
                    if abs(current_momentum) > df["count"].std()
                    else (
                        "Moderate"
                        if abs(current_momentum) > df["count"].std() / 2
                        else "Weak"
                    )
                ),
            }

        return momentum_analysis

    def _compare_data_type_trends(self, time_series: Dict[str, pd.DataFrame]) -> Dict:
        """Compare trends between different data types."""
        comparisons = {}

        data_types = list(time_series.keys())

        # Calculate correlation between data types
        if len(data_types) > 1:
            correlations = {}

            for i, type1 in enumerate(data_types):
                for type2 in data_types[i + 1 :]:
                    df1 = time_series[type1]
                    df2 = time_series[type2]

                    if not df1.empty and not df2.empty:
                        # Align the dataframes by date
                        aligned_data = pd.merge(
                            df1[["count"]].rename(columns={"count": type1}),
                            df2[["count"]].rename(columns={"count": type2}),
                            left_index=True,
                            right_index=True,
                            how="inner",
                        )

                        if len(aligned_data) > 10:
                            correlation = aligned_data[type1].corr(aligned_data[type2])
                            if (
                                abs(correlation) > 0.3
                            ):  # Only report meaningful correlations
                                correlations[f"{type1}_vs_{type2}"] = {
                                    "correlation": round(correlation, 3),
                                    "strength": (
                                        "Strong"
                                        if abs(correlation) > 0.7
                                        else "Moderate"
                                    ),
                                    "direction": (
                                        "Positive" if correlation > 0 else "Negative"
                                    ),
                                }

            if correlations:
                comparisons["activity_correlations"] = correlations

        # Compare growth rates
        if len(data_types) > 1:
            growth_comparison = {}

            for data_type, df in time_series.items():
                if not df.empty and len(df) > 4:
                    df["week"] = df.index.to_period("W")
                    weekly_totals = df.groupby("week")["count"].sum()

                    if len(weekly_totals) > 2:
                        total_growth = (
                            (weekly_totals.iloc[-1] - weekly_totals.iloc[0])
                            / max(weekly_totals.iloc[0], 1)
                        ) * 100
                        growth_comparison[data_type] = round(total_growth, 1)

            if growth_comparison:
                fastest_growing = max(growth_comparison, key=growth_comparison.get)
                slowest_growing = min(growth_comparison, key=growth_comparison.get)

                comparisons["growth_leaders"] = {
                    "fastest_growing": {
                        "data_type": fastest_growing,
                        "growth_rate": growth_comparison[fastest_growing],
                    },
                    "slowest_growing": {
                        "data_type": slowest_growing,
                        "growth_rate": growth_comparison[slowest_growing],
                    },
                }

        return comparisons

    def _project_future_trends(self, time_series: Dict[str, pd.DataFrame]) -> Dict:
        """Project future trends based on historical data."""
        projections = {}

        for data_type, df in time_series.items():
            if df.empty or len(df) < 20:  # Need substantial historical data
                continue

            # Use linear regression for simple trend projection
            df["day_number"] = range(len(df))

            # Fit trend line
            slope, intercept, r_value, p_value, std_err = stats.linregress(
                df["day_number"], df["count"]
            )

            if abs(r_value) > 0.3:  # Only project if there's a meaningful trend
                # Project next 30 days
                future_days = 30
                last_day = df["day_number"].iloc[-1]

                projected_values = []
                for day in range(last_day + 1, last_day + future_days + 1):
                    projected_value = max(
                        0, slope * day + intercept
                    )  # Don't go below 0
                    projected_values.append(projected_value)

                projections[data_type] = {
                    "trend_direction": "Increasing" if slope > 0 else "Decreasing",
                    "trend_strength": abs(r_value),
                    "daily_change_rate": round(slope, 3),
                    "projected_30_day_average": round(np.mean(projected_values), 1),
                    "confidence": (
                        "High"
                        if abs(r_value) > 0.7
                        else "Medium" if abs(r_value) > 0.5 else "Low"
                    ),
                }

        return projections

    def _analyze_year_progression(self, time_series: Dict[str, pd.DataFrame]) -> Dict:
        """Analyze how the year progressed across different metrics."""
        year_progression = {}

        for data_type, df in time_series.items():
            if df.empty:
                continue

            # Divide year into quarters
            df["quarter"] = df.index.to_period("Q")
            quarterly_stats = (
                df.groupby("quarter").agg({"count": ["sum", "mean", "std"]}).round(2)
            )

            quarterly_stats.columns = ["total", "average", "variability"]

            if len(quarterly_stats) >= 2:
                year_progression[data_type] = {"quarterly_breakdown": {}}

                for quarter in quarterly_stats.index:
                    quarter_data = quarterly_stats.loc[quarter]
                    year_progression[data_type]["quarterly_breakdown"][str(quarter)] = {
                        "total_activity": int(quarter_data["total"]),
                        "daily_average": round(quarter_data["average"], 1),
                        "consistency": round(
                            1
                            - (
                                quarter_data["variability"]
                                / max(quarter_data["average"], 1)
                            ),
                            2,
                        ),
                    }

                # Analyze year progression
                q1_total = quarterly_stats["total"].iloc[0]
                q4_total = (
                    quarterly_stats["total"].iloc[-1]
                    if len(quarterly_stats) >= 4
                    else quarterly_stats["total"].iloc[-1]
                )

                year_change = ((q4_total - q1_total) / max(q1_total, 1)) * 100

                year_progression[data_type]["year_evolution"] = {
                    "first_quarter_total": int(q1_total),
                    "last_quarter_total": int(q4_total),
                    "year_over_year_change": round(year_change, 1),
                    "progression_type": (
                        "Strong Growth"
                        if year_change > 50
                        else (
                            "Growth"
                            if year_change > 10
                            else "Stable" if abs(year_change) <= 10 else "Decline"
                        )
                    ),
                }

        return year_progression

    def _generate_trend_insights(self, trends: Dict) -> List[str]:
        """Generate human-readable insights from trend analysis."""
        insights = []

        # Volume trend insights
        volume_trends = trends.get("volume_trends", {})
        for data_type, trend_data in volume_trends.items():
            trend_direction = trend_data.get("trend_direction", "Stable")
            if trend_direction != "Stable":
                activity_name = data_type.replace("_", " ")
                insights.append(
                    f"📈 Your {activity_name} activity showed a {trend_direction.lower()} trend throughout the year"
                )

        # Growth analysis insights
        growth_analysis = trends.get("growth_analysis", {})
        for data_type, growth_data in growth_analysis.items():
            growth_phase = growth_data.get("growth_phase")
            if growth_phase and growth_phase != "Stable":
                activity_name = data_type.replace("_", " ")
                insights.append(
                    f"🚀 {activity_name.title()} experienced {growth_phase.lower()} this year"
                )

        # Seasonal insights
        seasonal_trends = trends.get("seasonal_trends", {})
        for data_type, seasonal_data in seasonal_trends.items():
            peak_season = seasonal_data.get("peak_season")
            if peak_season:
                activity_name = data_type.replace("_", " ")
                insights.append(
                    f"🌟 {peak_season} was your peak {activity_name} season"
                )

        # Behavioral evolution
        behavioral_evolution = trends.get("behavioral_evolution", {})
        if "messaging_evolution" in behavioral_evolution:
            msg_trend = behavioral_evolution["messaging_evolution"].get(
                "message_length_trend"
            )
            if msg_trend != "Consistent":
                insights.append(
                    f"💬 Your messages became {msg_trend.lower()} over the course of the year"
                )

        # Change points
        change_points = trends.get("change_points", {})
        if change_points:
            for data_type, changes in change_points.items():
                if changes:
                    activity_name = data_type.replace("_", " ")
                    major_changes = len(
                        [c for c in changes if c.get("change_magnitude", 0) > 1]
                    )
                    if major_changes > 0:
                        insights.append(
                            f"📊 Your {activity_name} activity had {major_changes} significant shifts this year"
                        )

        return insights

    def generate_shareable_insights(self, trends: Dict) -> List[str]:
        """Generate shareable social media insights from trend analysis."""
        shareable = []

        # Growth insights
        growth_analysis = trends.get("growth_analysis", {})
        for data_type, growth_data in growth_analysis.items():
            total_growth = growth_data.get("total_growth", 0)
            if total_growth > 25:
                activity_name = data_type.replace("_", " ")
                shareable.append(
                    f"📈 {activity_name.title()} grew by {total_growth:.0f}% this year!"
                )

        # Seasonal peaks
        seasonal_trends = trends.get("seasonal_trends", {})
        most_active_seasons = []
        for data_type, seasonal_data in seasonal_trends.items():
            peak_season = seasonal_data.get("peak_season")
            if peak_season:
                most_active_seasons.append(peak_season)

        if most_active_seasons:
            common_peak = Counter(most_active_seasons).most_common(1)[0][0]
            shareable.append(
                f"🌟 {common_peak} was my most active season across all activities!"
            )

        # Volume achievements
        volume_trends = trends.get("volume_trends", {})
        total_activities = sum(
            trend_data.get("total_volume", 0) for trend_data in volume_trends.values()
        )

        if total_activities > 1000:
            shareable.append(
                f"🎯 Tracked {total_activities:,} digital activities this year!"
            )

        # Momentum insights
        momentum_analysis = trends.get("momentum_analysis", {})
        positive_momentum_activities = [
            data_type
            for data_type, momentum_data in momentum_analysis.items()
            if momentum_data.get("momentum_direction") == "Positive"
        ]

        if len(positive_momentum_activities) >= 2:
            shareable.append(
                f"🚀 Finished the year with positive momentum in {len(positive_momentum_activities)} areas!"
            )

        return shareable
