"""
Photo Parser for Digital Life Wrapped
Extracts EXIF data and metadata from photo collections
"""

import os
from datetime import datetime
from typing import Dict, List, Optional
import json
from PIL import Image
from PIL.ExifTags import TAGS
import exifread


class PhotoParser:
    """Parses photo collections and extracts comprehensive metadata."""

    def __init__(self):
        self.supported_formats = {
            ".jpg",
            ".jpeg",
            ".png",
            ".tiff",
            ".tif",
            ".heic",
            ".webp",
        }

    def parse_directory(self, directory_path: str) -> List[Dict]:
        """Parse all photos in a directory and subdirectories."""
        photos_data = []

        for root, dirs, files in os.walk(directory_path):
            for file in files:
                if self._is_supported_image(file):
                    file_path = os.path.join(root, file)
                    try:
                        photo_data = self.parse_single_photo(file_path)
                        if photo_data:
                            photos_data.append(photo_data)
                    except Exception as e:
                        print(f"Error processing {file_path}: {str(e)}")

        return photos_data

    def parse_single_photo(self, file_path: str) -> Optional[Dict]:
        """Extract all metadata from a single photo."""
        if not os.path.exists(file_path):
            return None

        photo_data = {
            "file_path": file_path,
            "filename": os.path.basename(file_path),
            "file_size": os.path.getsize(file_path),
            "file_modified": datetime.fromtimestamp(
                os.path.getmtime(file_path)
            ).isoformat(),
            "exif_data": {},
            "camera_info": {},
            "location_data": {},
            "technical_data": {},
            "datetime_taken": None,
        }

        try:
            # Extract EXIF data using PIL
            with Image.open(file_path) as img:
                photo_data["dimensions"] = img.size
                photo_data["mode"] = img.mode

                exif_data = img._getexif()
                if exif_data:
                    photo_data["exif_data"] = self._process_exif_data(exif_data)
                    photo_data["camera_info"] = self._extract_camera_info(exif_data)
                    photo_data["location_data"] = self._extract_gps_info(exif_data)
                    photo_data["technical_data"] = self._extract_technical_info(
                        exif_data
                    )
                    photo_data["datetime_taken"] = self._extract_datetime(exif_data)

        except Exception as e:
            print(f"PIL processing failed for {file_path}: {str(e)}")
            # Fallback to exifread
            try:
                with open(file_path, "rb") as f:
                    tags = exifread.process_file(f)
                    photo_data["exif_data"] = self._process_exifread_tags(tags)
            except Exception as e2:
                print(f"ExifRead processing also failed for {file_path}: {str(e2)}")

        return photo_data

    def _is_supported_image(self, filename: str) -> bool:
        """Check if file is a supported image format."""
        return os.path.splitext(filename.lower())[1] in self.supported_formats

    def _process_exif_data(self, exif_data: dict) -> dict:
        """Convert EXIF data to readable format."""
        processed = {}
        for tag, value in exif_data.items():
            decoded = TAGS.get(tag, tag)
            if isinstance(value, bytes):
                try:
                    value = value.decode("utf-8")
                except Exception as e:
                    print(f"EXCEPTION ({type(e)}) - {e}")
                    value = str(value)
            processed[decoded] = value
        return processed

    def _extract_camera_info(self, exif_data: dict) -> dict:
        """Extract camera-specific information."""
        camera_info = {}

        # Camera make and model
        if 272 in exif_data:  # Make
            camera_info["make"] = str(exif_data[272])
        if 271 in exif_data:  # Model
            camera_info["model"] = str(exif_data[271])

        # Lens information
        if 42036 in exif_data:  # LensModel
            camera_info["lens"] = str(exif_data[42036])

        return camera_info

    def _extract_gps_info(self, exif_data: dict) -> dict:
        """Extract GPS location data if available."""
        gps_info = {}

        if 34853 in exif_data:  # GPSInfo
            gps_data = exif_data[34853]

            # Extract latitude
            if 2 in gps_data and 1 in gps_data:  # GPSLatitude and GPSLatitudeRef
                lat = self._convert_to_degrees(gps_data[2])
                if gps_data[1] == "S":
                    lat = -lat
                gps_info["latitude"] = lat

            # Extract longitude
            if 4 in gps_data and 3 in gps_data:  # GPSLongitude and GPSLongitudeRef
                lon = self._convert_to_degrees(gps_data[4])
                if gps_data[3] == "W":
                    lon = -lon
                gps_info["longitude"] = lon

            # Extract altitude
            if 6 in gps_data:  # GPSAltitude
                gps_info["altitude"] = float(gps_data[6])

        return gps_info

    def _extract_technical_info(self, exif_data: dict) -> dict:
        """Extract technical camera settings."""
        technical = {}

        # Exposure settings
        if 33434 in exif_data:  # ExposureTime
            technical["exposure_time"] = str(exif_data[33434])
        if 33437 in exif_data:  # FNumber
            technical["f_number"] = float(exif_data[33437])
        if 34855 in exif_data:  # ISO
            technical["iso"] = int(exif_data[34855])
        if 37386 in exif_data:  # FocalLength
            technical["focal_length"] = float(exif_data[37386])

        # Flash information
        if 37385 in exif_data:  # Flash
            technical["flash"] = bool(exif_data[37385] & 1)

        return technical

    def _extract_datetime(self, exif_data: dict) -> Optional[str]:
        """Extract the photo's creation datetime."""
        # Try different datetime tags
        datetime_tags = [
            36867,
            36868,
            306,
        ]  # DateTimeOriginal, DateTimeDigitized, DateTime

        for tag in datetime_tags:
            if tag in exif_data:
                try:
                    dt_str = str(exif_data[tag])
                    # Convert EXIF datetime format to ISO format
                    dt = datetime.strptime(dt_str, "%Y:%m:%d %H:%M:%S")
                    return dt.isoformat()
                except ValueError:
                    continue

        return None

    def _convert_to_degrees(self, value) -> float:
        """Convert GPS coordinates to decimal degrees."""
        d, m, s = value
        return float(d) + float(m) / 60.0 + float(s) / 3600.0

    def _process_exifread_tags(self, tags: dict) -> dict:
        """Process tags from exifread library."""
        processed = {}
        for key, value in tags.items():
            processed[key] = str(value)
        return processed

    def export_to_json(self, photos_data: List[Dict], output_path: str) -> None:
        """Export parsed photo data to JSON file."""
        with open(output_path, "w") as f:
            json.dump(photos_data, f, indent=2, default=str)
