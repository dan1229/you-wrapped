"""
Location Parser for Digital Life Wrapped
Parses location data from Google Takeout and other location history sources
"""

import json
import csv
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
import xml.etree.ElementTree as ET


class LocationParser:
    """Parses location data from various sources."""

    def __init__(self):
        self.supported_formats = {
            "json": self._parse_json_location,
            "csv": self._parse_csv_location,
            "kml": self._parse_kml_location,
            "gpx": self._parse_gpx_location,
        }

    def parse_location_data(self, file_path: str) -> List[Dict]:
        """Parse location data from various file formats."""
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        file_extension = file_path.suffix.lower().lstrip(".")

        # Handle Google Takeout naming patterns
        if "location" in file_path.name.lower() and file_extension == "json":
            return self._parse_google_takeout_location(file_path)

        if file_extension in self.supported_formats:
            return self.supported_formats[file_extension](file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")

    def _parse_google_takeout_location(self, file_path: Path) -> List[Dict]:
        """Parse Google Takeout Location History JSON format."""
        locations = []

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Handle different Google Takeout formats
        location_data = data.get("locations", data.get("timelineObjects", []))

        if isinstance(location_data, list):
            for item in location_data:
                location = self._parse_google_location_item(item)
                if location:
                    locations.append(location)

        return locations

    def _parse_google_location_item(self, item: Dict) -> Optional[Dict]:
        """Parse a single Google location item."""
        location = {}

        # Handle different Google Takeout formats
        if "latitudeE7" in item and "longitudeE7" in item:
            # Legacy format
            location["latitude"] = item["latitudeE7"] / 1e7
            location["longitude"] = item["longitudeE7"] / 1e7

            if "timestampMs" in item:
                timestamp = int(item["timestampMs"]) / 1000
                location["timestamp"] = datetime.fromtimestamp(timestamp).isoformat()

            if "accuracy" in item:
                location["accuracy"] = item["accuracy"]

            if "altitude" in item:
                location["altitude"] = item["altitude"]

            if "velocity" in item:
                location["velocity"] = item["velocity"]

            location["source"] = "google_takeout"

        elif "placeVisit" in item:
            # Timeline format - place visits
            place_visit = item["placeVisit"]
            location_data = place_visit.get("location", {})

            if "latitudeE7" in location_data and "longitudeE7" in location_data:
                location["latitude"] = location_data["latitudeE7"] / 1e7
                location["longitude"] = location_data["longitudeE7"] / 1e7

                duration = place_visit.get("duration", {})
                if "startTimestamp" in duration:
                    start_time = datetime.fromisoformat(
                        duration["startTimestamp"].replace("Z", "+00:00")
                    )
                    location["timestamp"] = start_time.isoformat()

                if "endTimestamp" in duration:
                    end_time = datetime.fromisoformat(
                        duration["endTimestamp"].replace("Z", "+00:00")
                    )
                    location["end_timestamp"] = end_time.isoformat()

                # Place information
                if "name" in location_data:
                    location["place_name"] = location_data["name"]

                if "address" in location_data:
                    location["address"] = location_data["address"]

                location["source"] = "google_timeline"
                location["visit_type"] = "place_visit"

        elif "activitySegment" in item:
            # Timeline format - activity segments
            activity = item["activitySegment"]

            start_location = activity.get("startLocation", {})
            end_location = activity.get("endLocation", {})

            # Use start location as primary
            if "latitudeE7" in start_location and "longitudeE7" in start_location:
                location["latitude"] = start_location["latitudeE7"] / 1e7
                location["longitude"] = start_location["longitudeE7"] / 1e7

                duration = activity.get("duration", {})
                if "startTimestamp" in duration:
                    start_time = datetime.fromisoformat(
                        duration["startTimestamp"].replace("Z", "+00:00")
                    )
                    location["timestamp"] = start_time.isoformat()

                if "endTimestamp" in duration:
                    end_time = datetime.fromisoformat(
                        duration["endTimestamp"].replace("Z", "+00:00")
                    )
                    location["end_timestamp"] = end_time.isoformat()

                # Activity type
                if "activityType" in activity:
                    location["activity_type"] = activity["activityType"]

                # Distance
                if "distance" in activity:
                    location["distance"] = activity["distance"]

                location["source"] = "google_timeline"
                location["visit_type"] = "activity_segment"

                # Add end location if different
                if (
                    "latitudeE7" in end_location
                    and "longitudeE7" in end_location
                    and (
                        end_location["latitudeE7"] != start_location["latitudeE7"]
                        or end_location["longitudeE7"] != start_location["longitudeE7"]
                    )
                ):

                    location["end_latitude"] = end_location["latitudeE7"] / 1e7
                    location["end_longitude"] = end_location["longitudeE7"] / 1e7

        return location if location else None

    def _parse_json_location(self, file_path: Path) -> List[Dict]:
        """Parse general JSON format location data."""
        locations = []

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Handle different JSON structures
        if isinstance(data, list):
            for item in data:
                location = self._normalize_location_data(item)
                if location:
                    locations.append(location)
        elif isinstance(data, dict):
            # Try common keys
            location_data = data.get(
                "locations", data.get("data", data.get("points", []))
            )
            for item in location_data:
                location = self._normalize_location_data(item)
                if location:
                    locations.append(location)

        return locations

    def _parse_csv_location(self, file_path: Path) -> List[Dict]:
        """Parse CSV format location data."""
        locations = []

        with open(file_path, "r", encoding="utf-8") as f:
            # Detect delimiter
            sample = f.read(1024)
            f.seek(0)

            delimiter = ","
            if sample.count(";") > sample.count(","):
                delimiter = ";"

            reader = csv.DictReader(f, delimiter=delimiter)

            for row in reader:
                location = self._normalize_location_from_csv(row)
                if location:
                    locations.append(location)

        return locations

    def _parse_kml_location(self, file_path: Path) -> List[Dict]:
        """Parse KML format location data."""
        locations = []

        try:
            tree = ET.parse(file_path)
            root = tree.getroot()

            # KML namespace
            ns = {"kml": "http://www.opengis.net/kml/2.2"}

            # Find all placemarks
            placemarks = root.findall(".//kml:Placemark", ns)

            for placemark in placemarks:
                location = {}

                # Get name
                name_elem = placemark.find("kml:name", ns)
                if name_elem is not None:
                    location["place_name"] = name_elem.text

                # Get description
                desc_elem = placemark.find("kml:description", ns)
                if desc_elem is not None:
                    location["description"] = desc_elem.text

                # Get coordinates
                coords_elem = placemark.find(".//kml:coordinates", ns)
                if coords_elem is not None:
                    coords_text = coords_elem.text.strip()
                    # KML format: longitude,latitude,altitude
                    coords_parts = coords_text.split(",")
                    if len(coords_parts) >= 2:
                        try:
                            location["longitude"] = float(coords_parts[0])
                            location["latitude"] = float(coords_parts[1])
                            if len(coords_parts) >= 3:
                                location["altitude"] = float(coords_parts[2])

                            location["source"] = "kml"
                            locations.append(location)
                        except ValueError:
                            continue

        except ET.ParseError as e:
            raise ValueError(f"Invalid KML format: {e}")

        return locations

    def _parse_gpx_location(self, file_path: Path) -> List[Dict]:
        """Parse GPX format location data."""
        locations = []

        try:
            tree = ET.parse(file_path)
            root = tree.getroot()

            # GPX namespace
            ns = {"gpx": "http://www.topografix.com/GPX/1/1"}

            # Find all track points
            track_points = root.findall(".//gpx:trkpt", ns)

            for point in track_points:
                location = {}

                # Get coordinates from attributes
                if "lat" in point.attrib and "lon" in point.attrib:
                    try:
                        location["latitude"] = float(point.attrib["lat"])
                        location["longitude"] = float(point.attrib["lon"])

                        # Get time
                        time_elem = point.find("gpx:time", ns)
                        if time_elem is not None:
                            location["timestamp"] = time_elem.text

                        # Get elevation
                        ele_elem = point.find("gpx:ele", ns)
                        if ele_elem is not None:
                            location["altitude"] = float(ele_elem.text)

                        # Get name
                        name_elem = point.find("gpx:name", ns)
                        if name_elem is not None:
                            location["place_name"] = name_elem.text

                        location["source"] = "gpx"
                        locations.append(location)

                    except ValueError:
                        continue

            # Also check waypoints
            waypoints = root.findall(".//gpx:wpt", ns)
            for waypoint in waypoints:
                location = {}

                if "lat" in waypoint.attrib and "lon" in waypoint.attrib:
                    try:
                        location["latitude"] = float(waypoint.attrib["lat"])
                        location["longitude"] = float(waypoint.attrib["lon"])

                        # Get name
                        name_elem = waypoint.find("gpx:name", ns)
                        if name_elem is not None:
                            location["place_name"] = name_elem.text

                        # Get description
                        desc_elem = waypoint.find("gpx:desc", ns)
                        if desc_elem is not None:
                            location["description"] = desc_elem.text

                        location["source"] = "gpx"
                        location["type"] = "waypoint"
                        locations.append(location)

                    except ValueError:
                        continue

        except ET.ParseError as e:
            raise ValueError(f"Invalid GPX format: {e}")

        return locations

    def _normalize_location_data(self, item: Dict) -> Optional[Dict]:
        """Normalize location data to standard format."""
        location = {}

        # Extract latitude and longitude
        lat = None
        lon = None

        # Try different key names
        lat_keys = ["latitude", "lat", "y", "latitudeE7"]
        lon_keys = ["longitude", "lon", "lng", "x", "longitudeE7"]

        for key in lat_keys:
            if key in item:
                try:
                    lat = float(item[key])
                    if key == "latitudeE7":
                        lat = lat / 1e7
                    break
                except (ValueError, TypeError):
                    continue

        for key in lon_keys:
            if key in item:
                try:
                    lon = float(item[key])
                    if key == "longitudeE7":
                        lon = lon / 1e7
                    break
                except (ValueError, TypeError):
                    continue

        if lat is not None and lon is not None:
            location["latitude"] = lat
            location["longitude"] = lon

            # Extract timestamp
            timestamp_keys = ["timestamp", "time", "date", "timestampMs"]
            for key in timestamp_keys:
                if key in item:
                    try:
                        if key == "timestampMs":
                            ts = int(item[key]) / 1000
                            location["timestamp"] = datetime.fromtimestamp(
                                ts
                            ).isoformat()
                        else:
                            location["timestamp"] = str(item[key])
                        break
                    except (ValueError, TypeError):
                        continue

            # Extract optional fields
            optional_fields = {
                "accuracy": ["accuracy", "acc"],
                "altitude": ["altitude", "alt", "elevation"],
                "velocity": ["velocity", "speed"],
                "place_name": ["name", "place_name", "location_name"],
                "address": ["address", "addr"],
                "activity_type": ["activity", "activity_type"],
            }

            for field, keys in optional_fields.items():
                for key in keys:
                    if key in item:
                        location[field] = item[key]
                        break

            location["source"] = item.get("source", "unknown")

            return location

        return None

    def _normalize_location_from_csv(self, row: Dict) -> Optional[Dict]:
        """Normalize CSV row to standard location format."""
        location = {}

        # Extract latitude and longitude
        lat = None
        lon = None

        lat_cols = ["Latitude", "latitude", "lat", "y", "Y"]
        lon_cols = ["Longitude", "longitude", "lon", "lng", "x", "X"]

        for col in lat_cols:
            if col in row and row[col]:
                try:
                    lat = float(row[col])
                    break
                except ValueError:
                    continue

        for col in lon_cols:
            if col in row and row[col]:
                try:
                    lon = float(row[col])
                    break
                except ValueError:
                    continue

        if lat is not None and lon is not None:
            location["latitude"] = lat
            location["longitude"] = lon

            # Extract timestamp
            time_cols = ["Timestamp", "timestamp", "Time", "time", "Date", "date"]
            for col in time_cols:
                if col in row and row[col]:
                    location["timestamp"] = row[col]
                    break

            # Extract optional fields
            optional_mappings = {
                "accuracy": ["Accuracy", "accuracy", "acc"],
                "altitude": ["Altitude", "altitude", "elevation", "alt"],
                "place_name": ["Name", "name", "place_name", "Location"],
                "address": ["Address", "address", "addr"],
                "activity_type": ["Activity", "activity", "type"],
            }

            for field, cols in optional_mappings.items():
                for col in cols:
                    if col in row and row[col]:
                        location[field] = row[col]
                        break

            location["source"] = "csv"

            return location

        return None

    def export_to_json(self, locations: List[Dict], output_path: str) -> None:
        """Export parsed location data to JSON file."""
        with open(output_path, "w") as f:
            json.dump(locations, f, indent=2, default=str)
