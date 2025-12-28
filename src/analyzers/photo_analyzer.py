"""
Photo Analyzer for Digital Life Wrapped
Analyzes photo collections to generate meaningful insights
"""

from datetime import datetime
from collections import Counter
from typing import Dict, List, Tuple
import pandas as pd
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
import numpy as np


class PhotoAnalyzer:
    """Analyzes photo data to generate insights for Digital Life Wrapped."""

    def __init__(self):
        self.geolocator = Nominatim(user_agent="digital_life_wrapped")

    def analyze_photos(self, photos_data: List[Dict]) -> Dict:
        """Generate comprehensive photo insights."""
        if not photos_data:
            return {"error": "No photo data provided"}

        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(photos_data)

        insights = {
            "total_photos": len(photos_data),
            "temporal_insights": self._analyze_temporal_patterns(df),
            "location_insights": self._analyze_locations(df),
            "camera_insights": self._analyze_camera_usage(df),
            "technical_insights": self._analyze_technical_settings(df),
            "top_stats": self._generate_top_stats(df),
            "monthly_breakdown": self._analyze_monthly_patterns(df),
            "photography_style": self._analyze_photography_style(df),
        }

        return insights

    def _analyze_temporal_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze when photos were taken throughout the year."""
        temporal_insights = {}

        # Convert datetime strings to datetime objects
        if "datetime_taken" in df.columns:
            df_with_dates = df[df["datetime_taken"].notna()].copy()
            if not df_with_dates.empty:
                df_with_dates["datetime_taken"] = pd.to_datetime(
                    df_with_dates["datetime_taken"]
                )

                # Most active month
                monthly_counts = df_with_dates["datetime_taken"].dt.month.value_counts()
                if not monthly_counts.empty:
                    most_active_month = monthly_counts.index[0]
                    temporal_insights["most_active_month"] = {
                        "month": datetime(
                            datetime.now().year, most_active_month, 1
                        ).strftime("%B"),
                        "count": int(monthly_counts.iloc[0]),
                    }

                # Hour analysis
                hourly_counts = (
                    df_with_dates["datetime_taken"].dt.hour.value_counts().sort_index()
                )
                peak_hour = hourly_counts.idxmax()
                temporal_insights["peak_photography_hour"] = {
                    "hour": int(peak_hour),
                    "period": (
                        "morning"
                        if peak_hour < 12
                        else "afternoon" if peak_hour < 18 else "evening"
                    ),
                    "count": int(hourly_counts[peak_hour]),
                }

                # Day of week analysis
                dow_counts = (
                    df_with_dates["datetime_taken"].dt.day_name().value_counts()
                )
                temporal_insights["favorite_day"] = {
                    "day": dow_counts.index[0],
                    "count": int(dow_counts.iloc[0]),
                }

                # Morning person analysis
                morning_photos = len(
                    df_with_dates[df_with_dates["datetime_taken"].dt.hour < 12]
                )
                morning_percentage = (morning_photos / len(df_with_dates)) * 100
                temporal_insights["morning_person"] = {
                    "percentage": round(morning_percentage, 1),
                    "is_morning_person": morning_percentage > 50,
                }

        return temporal_insights

    def _analyze_locations(self, df: pd.DataFrame) -> Dict:
        """Analyze photo locations and travel patterns."""
        location_insights = {}

        # Count photos with location data
        photos_with_location = df[
            df["location_data"].notna()
            & df["location_data"].apply(
                lambda x: bool(x.get("latitude") and x.get("longitude"))
            )
        ]

        if not photos_with_location.empty:
            # Extract coordinates
            coordinates = []
            locations = []

            for _, row in photos_with_location.iterrows():
                lat = row["location_data"].get("latitude")
                lon = row["location_data"].get("longitude")
                if lat and lon:
                    coordinates.append((lat, lon))
                    # Try to get city/location name
                    try:
                        location = self.geolocator.reverse(f"{lat}, {lon}", timeout=5)
                        if location:
                            city = self._extract_city_from_address(location.address)
                            locations.append(city)
                    except (GeocoderTimedOut, Exception):
                        locations.append("Unknown Location")

            if coordinates:
                location_insights["total_geotagged"] = len(coordinates)
                location_insights["unique_locations"] = len(set(coordinates))
                location_insights["cities_visited"] = len(set(locations))

                # Most photographed location
                location_counts = Counter(locations)
                if location_counts:
                    most_photographed = location_counts.most_common(1)[0]
                    location_insights["favorite_location"] = {
                        "location": most_photographed[0],
                        "photo_count": most_photographed[1],
                    }

                # Calculate travel distance (rough estimation)
                if len(coordinates) > 1:
                    distances = []
                    for i in range(1, len(coordinates)):
                        dist = self._calculate_distance(
                            coordinates[i - 1], coordinates[i]
                        )
                        distances.append(dist)

                    location_insights["estimated_travel_distance"] = {
                        "total_km": round(sum(distances), 2),
                        "average_distance_between_photos": round(np.mean(distances), 2),
                    }

        return location_insights

    def _analyze_camera_usage(self, df: pd.DataFrame) -> Dict:
        """Analyze camera equipment and usage patterns."""
        camera_insights = {}

        # Extract camera information
        cameras_used = []
        for _, row in df.iterrows():
            camera_info = row.get("camera_info", {})
            if camera_info:
                make = camera_info.get("make", "Unknown")
                model = camera_info.get("model", "Unknown")
                camera = f"{make} {model}".strip()
                if camera != "Unknown Unknown":
                    cameras_used.append(camera)

        if cameras_used:
            camera_counts = Counter(cameras_used)
            camera_insights["cameras_used"] = len(set(cameras_used))
            camera_insights["primary_camera"] = {
                "camera": camera_counts.most_common(1)[0][0],
                "photo_count": camera_counts.most_common(1)[0][1],
                "percentage": round(
                    (camera_counts.most_common(1)[0][1] / len(cameras_used)) * 100, 1
                ),
            }

            # Brand analysis
            brands = [camera.split()[0] for camera in cameras_used]
            brand_counts = Counter(brands)
            camera_insights["favorite_brand"] = {
                "brand": brand_counts.most_common(1)[0][0],
                "percentage": round(
                    (brand_counts.most_common(1)[0][1] / len(brands)) * 100, 1
                ),
            }

        return camera_insights

    def _analyze_technical_settings(self, df: pd.DataFrame) -> Dict:
        """Analyze technical camera settings and photography preferences."""
        technical_insights = {}

        # Collect technical data
        iso_values = []
        f_numbers = []
        focal_lengths = []
        flash_usage = []

        for _, row in df.iterrows():
            tech_data = row.get("technical_data", {})
            if tech_data:
                if "iso" in tech_data:
                    iso_values.append(tech_data["iso"])
                if "f_number" in tech_data:
                    f_numbers.append(tech_data["f_number"])
                if "focal_length" in tech_data:
                    focal_lengths.append(tech_data["focal_length"])
                if "flash" in tech_data:
                    flash_usage.append(tech_data["flash"])

        # ISO analysis
        if iso_values:
            technical_insights["iso_preferences"] = {
                "average_iso": round(np.mean(iso_values)),
                "most_used_iso": Counter(iso_values).most_common(1)[0][0],
                "low_light_percentage": round(
                    (len([iso for iso in iso_values if iso > 800]) / len(iso_values))
                    * 100,
                    1,
                ),
            }

        # Aperture analysis
        if f_numbers:
            technical_insights["aperture_preferences"] = {
                "average_aperture": round(np.mean(f_numbers), 1),
                "most_used_aperture": Counter(f_numbers).most_common(1)[0][0],
                "portrait_mode_percentage": round(
                    (len([f for f in f_numbers if f < 2.8]) / len(f_numbers)) * 100, 1
                ),
            }

        # Flash analysis
        if flash_usage:
            flash_used = sum(flash_usage)
            technical_insights["flash_usage"] = {
                "percentage_with_flash": round(
                    (flash_used / len(flash_usage)) * 100, 1
                ),
                "natural_light_preference": flash_used / len(flash_usage) < 0.3,
            }

        return technical_insights

    def _generate_top_stats(self, df: pd.DataFrame) -> List[Dict]:
        """Generate engaging top-level statistics."""
        stats = []

        total_photos = len(df)
        stats.append(
            {
                "title": "Your Memory Collection",
                "value": f"{total_photos:,} photos",
                "description": "captured throughout the year",
            }
        )

        # File size analysis
        if "file_size" in df.columns:
            total_size_mb = df["file_size"].sum() / (1024 * 1024)
            stats.append(
                {
                    "title": "Digital Memories Storage",
                    "value": f"{total_size_mb:.1f} MB",
                    "description": "of precious moments stored",
                }
            )

        # Photos with location
        photos_with_location = len(
            df[
                df["location_data"].notna()
                & df["location_data"].apply(lambda x: bool(x.get("latitude")))
            ]
        )
        if photos_with_location > 0:
            stats.append(
                {
                    "title": "Geotagged Adventures",
                    "value": f"{photos_with_location:,} photos",
                    "description": f"captured your journey ({round(photos_with_location/total_photos*100, 1)}% of all photos)",
                }
            )

        return stats

    def _analyze_monthly_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze photography patterns by month."""
        monthly_data = {}

        if "datetime_taken" in df.columns:
            df_with_dates = df[df["datetime_taken"].notna()].copy()
            if not df_with_dates.empty:
                df_with_dates["datetime_taken"] = pd.to_datetime(
                    df_with_dates["datetime_taken"]
                )
                df_with_dates["month"] = df_with_dates["datetime_taken"].dt.month

                for month in range(1, 13):
                    month_data = df_with_dates[df_with_dates["month"] == month]
                    month_name = datetime(datetime.now().year, month, 1).strftime("%B")

                    monthly_data[month_name] = {
                        "photo_count": len(month_data),
                        "percentage_of_year": (
                            round((len(month_data) / len(df_with_dates)) * 100, 1)
                            if len(df_with_dates) > 0
                            else 0
                        ),
                    }

        return monthly_data

    def _analyze_photography_style(self, df: pd.DataFrame) -> Dict:
        """Analyze photography style and preferences."""
        style_insights = {}

        # Analyze dimensions for portrait vs landscape preference
        portrait_count = 0
        landscape_count = 0
        square_count = 0

        for _, row in df.iterrows():
            if "dimensions" in row and row["dimensions"]:
                width, height = row["dimensions"]
                if height > width:
                    portrait_count += 1
                elif width > height:
                    landscape_count += 1
                else:
                    square_count += 1

        total_oriented = portrait_count + landscape_count + square_count
        if total_oriented > 0:
            style_insights["orientation_preference"] = {
                "portrait_percentage": round(
                    (portrait_count / total_oriented) * 100, 1
                ),
                "landscape_percentage": round(
                    (landscape_count / total_oriented) * 100, 1
                ),
                "square_percentage": round((square_count / total_oriented) * 100, 1),
                "preferred_orientation": max(
                    [
                        ("portrait", portrait_count),
                        ("landscape", landscape_count),
                        ("square", square_count),
                    ],
                    key=lambda x: x[1],
                )[0],
            }

        return style_insights

    def _extract_city_from_address(self, address: str) -> str:
        """Extract city name from geocoded address."""
        parts = address.split(", ")
        # Usually city is the second or third component
        for part in parts:
            if (
                not part.isdigit()
                and len(part) > 2
                and not any(char in part for char in ["Road", "Street", "Ave"])
            ):
                return part
        return parts[0] if parts else "Unknown Location"

    def _calculate_distance(
        self, coord1: Tuple[float, float], coord2: Tuple[float, float]
    ) -> float:
        """Calculate distance between two coordinates in kilometers (Haversine formula)."""
        from math import radians, cos, sin, asin, sqrt

        lat1, lon1 = coord1
        lat2, lon2 = coord2

        # Convert to radians
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])

        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        c = 2 * asin(sqrt(a))
        r = 6371  # Radius of earth in kilometers
        return c * r

    def generate_shareable_insights(self, insights: Dict) -> List[str]:
        """Generate shareable social media insights."""
        shareable = []

        # Total photos
        total = insights.get("total_photos", 0)
        shareable.append(f"📸 Captured {total:,} memories this year!")

        # Most active month
        temporal = insights.get("temporal_insights", {})
        if "most_active_month" in temporal:
            month_data = temporal["most_active_month"]
            shareable.append(
                f"🗓️ {month_data['month']} was my most photogenic month with {month_data['count']} photos!"
            )

        # Location insights
        location = insights.get("location_insights", {})
        if "cities_visited" in location:
            cities = location["cities_visited"]
            shareable.append(f"🌍 Explored {cities} different cities through my lens!")

        # Camera insights
        camera = insights.get("camera_insights", {})
        if "primary_camera" in camera:
            primary = camera["primary_camera"]
            shareable.append(
                f"📷 My trusty {primary['camera']} captured {primary['percentage']}% of my photos!"
            )

        # Morning person insight
        if "morning_person" in temporal:
            morning = temporal["morning_person"]
            if morning["is_morning_person"]:
                shareable.append(
                    f"🌅 I'm a morning photographer - {morning['percentage']}% of my photos were taken before noon!"
                )
            else:
                shareable.append(
                    f"🌙 I prefer golden hour and evening shots - only {morning['percentage']}% taken in the morning!"
                )

        return shareable
