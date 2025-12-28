"""
Location Analyzer for Digital Life Wrapped
Analyzes location data to generate travel and movement insights
"""

from datetime import datetime
from collections import defaultdict, Counter
from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt


class LocationAnalyzer:
    """Analyzes location data to generate travel and movement insights."""

    def __init__(self):
        self.earth_radius_km = 6371

    def analyze_locations(self, locations_data: List[Dict]) -> Dict:
        """Generate comprehensive location and travel insights."""
        if not locations_data:
            return {"error": "No location data provided"}

        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(locations_data)

        # Clean and prepare data
        df = self._clean_location_data(df)

        insights = {
            "total_data_points": len(locations_data),
            "travel_insights": self._analyze_travel_patterns(df),
            "geographic_insights": self._analyze_geographic_distribution(df),
            "temporal_insights": self._analyze_temporal_patterns(df),
            "activity_insights": self._analyze_activities(df),
            "place_insights": self._analyze_places(df),
            "movement_metrics": self._calculate_movement_metrics(df),
            "exploration_metrics": self._analyze_exploration_patterns(df),
            "top_stats": self._generate_top_stats(df),
            "distance_analysis": self._analyze_distances(df),
        }

        return insights

    def _clean_location_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and prepare location data for analysis."""
        # Remove rows without proper coordinates
        df = df.dropna(subset=["latitude", "longitude"])

        # Validate coordinate ranges
        df = df[
            (df["latitude"].between(-90, 90)) & (df["longitude"].between(-180, 180))
        ]

        # Convert timestamp to datetime
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

        # Sort by timestamp
        if "timestamp" in df.columns:
            df = df.sort_values("timestamp").reset_index(drop=True)

        return df

    def _analyze_travel_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze travel and movement patterns."""
        travel_insights = {}

        if len(df) < 2:
            return travel_insights

        # Calculate distances between consecutive points
        distances = []
        total_distance = 0

        for i in range(1, len(df)):
            dist = self._haversine_distance(
                (df.iloc[i - 1]["latitude"], df.iloc[i - 1]["longitude"]),
                (df.iloc[i]["latitude"], df.iloc[i]["longitude"]),
            )
            distances.append(dist)
            total_distance += dist

        if distances:
            travel_insights["distance_metrics"] = {
                "total_distance_km": round(total_distance, 2),
                "average_distance_between_points": round(np.mean(distances), 2),
                "longest_single_movement": round(max(distances), 2),
                "movement_count": len(distances),
            }

            # Classify movements
            long_movements = [d for d in distances if d > 50]  # > 50km
            medium_movements = [d for d in distances if 5 < d <= 50]  # 5-50km
            short_movements = [d for d in distances if d <= 5]  # <= 5km

            travel_insights["movement_classification"] = {
                "long_distance_trips": len(long_movements),
                "medium_distance_movements": len(medium_movements),
                "local_movements": len(short_movements),
                "travel_vs_local_ratio": (
                    round(len(long_movements) / len(short_movements), 2)
                    if short_movements
                    else 0
                ),
            }

            # Estimate travel frequency
            if "timestamp" in df.columns and not df["timestamp"].isna().all():
                df_with_time = df[df["timestamp"].notna()].copy()
                if len(df_with_time) > 1:
                    time_span = (
                        df_with_time["timestamp"].max()
                        - df_with_time["timestamp"].min()
                    ).days

                    if time_span > 0:
                        travel_insights["travel_frequency"] = {
                            "days_tracked": time_span,
                            "average_km_per_day": round(total_distance / time_span, 2),
                            "active_travel_days": len([d for d in distances if d > 1]),
                        }

        return travel_insights

    def _analyze_geographic_distribution(self, df: pd.DataFrame) -> Dict:
        """Analyze geographic spread and coverage."""
        geo_insights = {}

        if not df.empty:
            # Calculate bounding box
            lat_min, lat_max = df["latitude"].min(), df["latitude"].max()
            lon_min, lon_max = df["longitude"].min(), df["longitude"].max()

            geo_insights["geographic_bounds"] = {
                "northernmost_latitude": lat_max,
                "southernmost_latitude": lat_min,
                "easternmost_longitude": lon_max,
                "westernmost_longitude": lon_min,
                "latitude_span": round(lat_max - lat_min, 4),
                "longitude_span": round(lon_max - lon_min, 4),
            }

            # Calculate center point
            center_lat = (lat_min + lat_max) / 2
            center_lon = (lon_min + lon_max) / 2

            geo_insights["geographic_center"] = {
                "latitude": round(center_lat, 6),
                "longitude": round(center_lon, 6),
            }

            # Calculate maximum distance from center (exploration radius)
            max_distance_from_center = 0
            for _, row in df.iterrows():
                dist = self._haversine_distance(
                    (center_lat, center_lon), (row["latitude"], row["longitude"])
                )
                max_distance_from_center = max(max_distance_from_center, dist)

            geo_insights["exploration_radius"] = {
                "max_distance_from_center_km": round(max_distance_from_center, 2),
                "exploration_area_estimate_km2": round(
                    np.pi * max_distance_from_center**2, 2
                ),
            }

            # Location clustering (simplified)
            unique_locations = self._cluster_nearby_locations(df)
            geo_insights["location_clusters"] = {
                "unique_locations_visited": len(unique_locations),
                "average_points_per_location": (
                    round(len(df) / len(unique_locations), 1) if unique_locations else 0
                ),
            }

        return geo_insights

    def _analyze_temporal_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze when and how movement occurs over time."""
        temporal_insights = {}

        if "timestamp" in df.columns and not df["timestamp"].isna().all():
            df_with_time = df[df["timestamp"].notna()].copy()

            if not df_with_time.empty:
                # Hour analysis
                df_with_time["hour"] = df_with_time["timestamp"].dt.hour
                hourly_activity = df_with_time["hour"].value_counts().sort_index()

                if not hourly_activity.empty:
                    most_active_hour = hourly_activity.idxmax()
                    temporal_insights["daily_patterns"] = {
                        "most_active_hour": int(most_active_hour),
                        "activity_period": self._get_period_name(most_active_hour),
                        "points_in_peak_hour": int(hourly_activity[most_active_hour]),
                    }

                # Day of week analysis
                df_with_time["day_of_week"] = df_with_time["timestamp"].dt.day_name()
                daily_activity = df_with_time["day_of_week"].value_counts()

                temporal_insights["weekly_patterns"] = {
                    "most_active_day": daily_activity.index[0],
                    "points_on_most_active_day": int(daily_activity.iloc[0]),
                }

                # Monthly analysis
                df_with_time["month"] = df_with_time["timestamp"].dt.month
                monthly_activity = df_with_time["month"].value_counts()

                if not monthly_activity.empty:
                    most_active_month = monthly_activity.idxmax()
                    temporal_insights["monthly_patterns"] = {
                        "most_active_month": datetime(
                            datetime.now().year, most_active_month, 1
                        ).strftime("%B"),
                        "points_in_most_active_month": int(
                            monthly_activity[most_active_month]
                        ),
                    }

        return temporal_insights

    def _analyze_activities(self, df: pd.DataFrame) -> Dict:
        """Analyze activities and movement types."""
        activity_insights = {}

        if "activity_type" in df.columns:
            activities = df[df["activity_type"].notna()]

            if not activities.empty:
                activity_counts = activities["activity_type"].value_counts()

                activity_insights["activity_breakdown"] = {}
                total_activities = len(activities)

                for activity in activity_counts.index:
                    count = activity_counts[activity]
                    activity_insights["activity_breakdown"][activity] = {
                        "count": int(count),
                        "percentage": round((count / total_activities) * 100, 1),
                    }

                activity_insights["primary_activity"] = {
                    "activity": activity_counts.index[0],
                    "percentage": round(
                        (activity_counts.iloc[0] / total_activities) * 100, 1
                    ),
                }

        # Analyze velocity data if available
        if "velocity" in df.columns:
            velocities = df[df["velocity"].notna()]["velocity"]

            if not velocities.empty:
                activity_insights["speed_analysis"] = {
                    "average_speed": round(velocities.mean(), 2),
                    "max_speed": round(velocities.max(), 2),
                    "speed_variance": round(velocities.std(), 2),
                }

        return activity_insights

    def _analyze_places(self, df: pd.DataFrame) -> Dict:
        """Analyze specific places visited."""
        place_insights = {}

        if "place_name" in df.columns:
            places = df[df["place_name"].notna()]

            if not places.empty:
                place_counts = places["place_name"].value_counts()

                place_insights["place_visits"] = {
                    "unique_places": len(place_counts),
                    "most_visited_place": {
                        "name": place_counts.index[0],
                        "visit_count": int(place_counts.iloc[0]),
                    },
                }

                # Top 10 places
                place_insights["top_places"] = [
                    {"place": place, "visits": int(count)}
                    for place, count in place_counts.head(10).items()
                ]

        if "address" in df.columns:
            addresses = df[df["address"].notna()]

            if not addresses.empty:
                # Extract city information from addresses
                cities = []
                for address in addresses["address"]:
                    city = self._extract_city_from_address(str(address))
                    if city:
                        cities.append(city)

                if cities:
                    city_counts = Counter(cities)
                    place_insights["cities_visited"] = {
                        "unique_cities": len(city_counts),
                        "most_visited_city": {
                            "city": city_counts.most_common(1)[0][0],
                            "visits": city_counts.most_common(1)[0][1],
                        },
                    }

        return place_insights

    def _calculate_movement_metrics(self, df: pd.DataFrame) -> Dict:
        """Calculate advanced movement and mobility metrics."""
        metrics = {}

        if len(df) < 2:
            return metrics

        # Calculate movement radius (how far from home base)
        if not df.empty:
            # Assume most frequent location cluster is "home"
            location_clusters = self._cluster_nearby_locations(df, threshold_km=2)
            if location_clusters:
                largest_cluster = max(location_clusters, key=len)
                home_lat = np.mean([point[0] for point in largest_cluster])
                home_lon = np.mean([point[1] for point in largest_cluster])

                distances_from_home = []
                for _, row in df.iterrows():
                    dist = self._haversine_distance(
                        (home_lat, home_lon), (row["latitude"], row["longitude"])
                    )
                    distances_from_home.append(dist)

                if distances_from_home:
                    metrics["mobility_metrics"] = {
                        "estimated_home_latitude": round(home_lat, 6),
                        "estimated_home_longitude": round(home_lon, 6),
                        "max_distance_from_home": round(max(distances_from_home), 2),
                        "average_distance_from_home": round(
                            np.mean(distances_from_home), 2
                        ),
                        "home_bound_percentage": round(
                            (
                                len([d for d in distances_from_home if d < 5])
                                / len(distances_from_home)
                            )
                            * 100,
                            1,
                        ),
                    }

        return metrics

    def _analyze_exploration_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze exploration and discovery patterns."""
        exploration = {}

        if not df.empty and "timestamp" in df.columns:
            df_with_time = df[df["timestamp"].notna()].copy()

            if not df_with_time.empty:
                # Calculate new locations discovered over time
                df_sorted = df_with_time.sort_values("timestamp")
                visited_locations = set()
                monthly_new_locations = defaultdict(int)

                for _, row in df_sorted.iterrows():
                    location_key = (
                        round(row["latitude"], 3),
                        round(row["longitude"], 3),
                    )

                    if location_key not in visited_locations:
                        visited_locations.add(location_key)
                        month = row["timestamp"].strftime("%Y-%m")
                        monthly_new_locations[month] += 1

                if monthly_new_locations:
                    peak_exploration_month = max(
                        monthly_new_locations, key=monthly_new_locations.get
                    )
                    exploration["exploration_patterns"] = {
                        "total_unique_locations": len(visited_locations),
                        "peak_exploration_month": peak_exploration_month,
                        "new_locations_in_peak_month": monthly_new_locations[
                            peak_exploration_month
                        ],
                        "average_new_locations_per_month": round(
                            np.mean(list(monthly_new_locations.values())), 1
                        ),
                    }

                # Adventure score based on distance from usual areas
                location_clusters = self._cluster_nearby_locations(df)
                if len(location_clusters) > 1:
                    # Calculate spread of exploration
                    cluster_centers = []
                    for cluster in location_clusters:
                        center_lat = np.mean([point[0] for point in cluster])
                        center_lon = np.mean([point[1] for point in cluster])
                        cluster_centers.append((center_lat, center_lon))

                    # Calculate distances between cluster centers
                    cluster_distances = []
                    for i in range(len(cluster_centers)):
                        for j in range(i + 1, len(cluster_centers)):
                            dist = self._haversine_distance(
                                cluster_centers[i], cluster_centers[j]
                            )
                            cluster_distances.append(dist)

                    if cluster_distances:
                        adventure_score = min(
                            100, (np.mean(cluster_distances) / 10) * 100
                        )  # Normalize to 0-100
                        exploration["adventure_metrics"] = {
                            "adventure_score": round(adventure_score, 1),
                            "exploration_clusters": len(location_clusters),
                            "average_distance_between_clusters": round(
                                np.mean(cluster_distances), 2
                            ),
                        }

        return exploration

    def _analyze_distances(self, df: pd.DataFrame) -> Dict:
        """Analyze distance-related insights."""
        distance_insights = {}

        if len(df) >= 2:
            # Calculate all pairwise distances
            coordinates = [
                (row["latitude"], row["longitude"]) for _, row in df.iterrows()
            ]

            all_distances = []
            for i in range(len(coordinates)):
                for j in range(i + 1, len(coordinates)):
                    dist = self._haversine_distance(coordinates[i], coordinates[j])
                    all_distances.append(dist)

            if all_distances:
                distance_insights["distance_statistics"] = {
                    "max_distance_between_any_points": round(max(all_distances), 2),
                    "min_distance_between_any_points": round(min(all_distances), 2),
                    "average_distance_between_all_points": round(
                        np.mean(all_distances), 2
                    ),
                    "distance_standard_deviation": round(np.std(all_distances), 2),
                }

                # Categorize by distance ranges
                local_distances = [d for d in all_distances if d < 10]  # < 10km
                regional_distances = [
                    d for d in all_distances if 10 <= d < 100
                ]  # 10-100km
                long_distances = [d for d in all_distances if d >= 100]  # >= 100km

                distance_insights["distance_categories"] = {
                    "local_connections": len(local_distances),
                    "regional_connections": len(regional_distances),
                    "long_distance_connections": len(long_distances),
                    "travel_scope": (
                        "International"
                        if max(all_distances) > 1000
                        else "National" if max(all_distances) > 500 else "Regional"
                    ),
                }

        return distance_insights

    def _generate_top_stats(self, df: pd.DataFrame) -> List[Dict]:
        """Generate engaging top-level statistics."""
        stats = []

        total_points = len(df)
        stats.append(
            {
                "title": "Your Location Journey",
                "value": f"{total_points:,} data points",
                "description": "tracking your movements",
            }
        )

        # Calculate total distance if possible
        if len(df) >= 2:
            total_distance = 0
            for i in range(1, len(df)):
                dist = self._haversine_distance(
                    (df.iloc[i - 1]["latitude"], df.iloc[i - 1]["longitude"]),
                    (df.iloc[i]["latitude"], df.iloc[i]["longitude"]),
                )
                total_distance += dist

            stats.append(
                {
                    "title": "Distance Traveled",
                    "value": f"{total_distance:,.1f} km",
                    "description": "total movement tracked",
                }
            )

        # Unique locations
        unique_locations = self._cluster_nearby_locations(df)
        stats.append(
            {
                "title": "Places Explored",
                "value": f"{len(unique_locations)} locations",
                "description": "unique places visited",
            }
        )

        return stats

    def _cluster_nearby_locations(
        self, df: pd.DataFrame, threshold_km: float = 1.0
    ) -> List[List[Tuple]]:
        """Cluster nearby location points together."""
        if df.empty:
            return []

        coordinates = [(row["latitude"], row["longitude"]) for _, row in df.iterrows()]
        clusters = []

        for coord in coordinates:
            # Find if this coordinate belongs to an existing cluster
            assigned = False
            for cluster in clusters:
                # Check distance to cluster center
                cluster_center_lat = np.mean([point[0] for point in cluster])
                cluster_center_lon = np.mean([point[1] for point in cluster])

                distance = self._haversine_distance(
                    coord, (cluster_center_lat, cluster_center_lon)
                )

                if distance <= threshold_km:
                    cluster.append(coord)
                    assigned = True
                    break

            if not assigned:
                clusters.append([coord])

        return clusters

    def _haversine_distance(
        self, coord1: Tuple[float, float], coord2: Tuple[float, float]
    ) -> float:
        """Calculate the great circle distance between two points on Earth in kilometers."""
        lat1, lon1 = coord1
        lat2, lon2 = coord2

        # Convert to radians
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])

        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        c = 2 * asin(sqrt(a))

        return c * self.earth_radius_km

    def _extract_city_from_address(self, address: str) -> Optional[str]:
        """Extract city name from an address string."""
        if not address or not isinstance(address, str):
            return None

        # Split by common separators
        parts = address.replace(",", "|").replace(";", "|").split("|")

        for part in parts:
            part = part.strip()
            # Look for parts that might be city names
            if (
                len(part) > 2
                and not part.isdigit()
                and not any(
                    keyword in part.lower()
                    for keyword in ["road", "street", "ave", "blvd", "zip", "postal"]
                )
            ):
                return part

        return None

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

        # Total distance
        travel = insights.get("travel_insights", {})
        distance_metrics = travel.get("distance_metrics", {})
        total_distance = distance_metrics.get("total_distance_km", 0)

        if total_distance > 0:
            if total_distance > 10000:
                shareable.append(
                    f"🌍 Traveled {total_distance:,.0f}km this year - that's like going around the Earth!"
                )
            else:
                shareable.append(
                    f"🚗 Covered {total_distance:,.0f}km in my adventures!"
                )

        # Unique locations
        geo = insights.get("geographic_insights", {})
        clusters = geo.get("location_clusters", {})
        unique_locations = clusters.get("unique_locations_visited", 0)

        if unique_locations > 0:
            shareable.append(
                f"📍 Visited {unique_locations} unique locations this year!"
            )

        # Movement classification
        movement_class = travel.get("movement_classification", {})
        long_trips = movement_class.get("long_distance_trips", 0)
        if long_trips > 0:
            shareable.append(f"✈️ Made {long_trips} long-distance trips this year!")

        # Adventure score
        exploration = insights.get("exploration_metrics", {})
        adventure = exploration.get("adventure_metrics", {})
        adventure_score = adventure.get("adventure_score", 0)

        if adventure_score > 70:
            shareable.append(
                f"🗺️ Adventure level: {adventure_score:.0f}/100 - Major explorer!"
            )
        elif adventure_score > 40:
            shareable.append(
                f"🥾 Adventure level: {adventure_score:.0f}/100 - Solid explorer!"
            )

        # Most active time
        temporal = insights.get("temporal_insights", {})
        daily = temporal.get("daily_patterns", {})
        active_period = daily.get("activity_period", "")

        if active_period:
            shareable.append(
                f"⏰ Most active during the {active_period} - that's when I explore!"
            )

        return shareable
