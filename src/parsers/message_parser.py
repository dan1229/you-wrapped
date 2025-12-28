"""
Message Parser for Digital Life Wrapped
Parses text messages from various formats (iPhone, Android exports)
"""

import json
import csv
import re
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Union
import xml.etree.ElementTree as ET
from pathlib import Path


class MessageParser:
    """Parses text message data from various export formats."""

    def __init__(self):
        self.supported_formats = {
            "json": self._parse_json_messages,
            "csv": self._parse_csv_messages,
            "txt": self._parse_txt_messages,
            "xml": self._parse_xml_messages,
            "db": self._parse_db_messages,
            "sqlite": self._parse_db_messages,
        }

    def parse_messages(self, file_path: str) -> List[Dict]:
        """Parse messages from various file formats."""
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        file_extension = file_path.suffix.lower().lstrip(".")

        if file_extension in self.supported_formats:
            return self.supported_formats[file_extension](file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")

    def _parse_json_messages(self, file_path: Path) -> List[Dict]:
        """Parse JSON format messages (common for custom exports)."""
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        messages = []

        # Handle different JSON structures
        if isinstance(data, list):
            messages_data = data
        elif isinstance(data, dict):
            # Try common keys
            messages_data = data.get(
                "messages", data.get("data", data.get("conversations", []))
            )
        else:
            raise ValueError("Unsupported JSON structure")

        for msg in messages_data:
            parsed_msg = self._normalize_message(msg)
            if parsed_msg:
                messages.append(parsed_msg)

        return messages

    def _parse_csv_messages(self, file_path: Path) -> List[Dict]:
        """Parse CSV format messages."""
        messages = []

        with open(file_path, "r", encoding="utf-8", newline="") as f:
            # Try to detect delimiter
            sample = f.read(1024)
            f.seek(0)

            delimiter = ","
            if sample.count(";") > sample.count(","):
                delimiter = ";"

            reader = csv.DictReader(f, delimiter=delimiter)

            for row in reader:
                parsed_msg = self._normalize_message_from_csv(row)
                if parsed_msg:
                    messages.append(parsed_msg)

        return messages

    def _parse_txt_messages(self, file_path: Path) -> List[Dict]:
        """Parse plain text format messages (WhatsApp, etc.)."""
        messages = []

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # WhatsApp format: [DD/MM/YYYY, HH:MM:SS] Contact Name: Message
        whatsapp_pattern = r"\[(\d{1,2}/\d{1,2}/\d{4},?\s+\d{1,2}:\d{2}:\d{2}(?:\s*[AP]M)?)\]\s*([^:]+):\s*(.*?)(?=\[\d|$)"

        # iOS Messages format variations
        ios_patterns = [
            r"(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+([^:]+):\s*(.*?)(?=\n\d{4}-|\n$|$)",
            r"(\w+\s+\d{1,2},\s+\d{4}\s+at\s+\d{1,2}:\d{2}\s*[AP]M)\s+([^:]+):\s*(.*?)(?=\n\w+\s+\d|$)",
        ]

        # Try WhatsApp format first
        matches = re.finditer(whatsapp_pattern, content, re.DOTALL | re.MULTILINE)

        for match in matches:
            timestamp_str, sender, text = match.groups()

            try:
                # Parse WhatsApp timestamp
                timestamp = self._parse_whatsapp_timestamp(timestamp_str)

                message = {
                    "timestamp": timestamp.isoformat() if timestamp else None,
                    "sender": sender.strip(),
                    "text": text.strip(),
                    "platform": "whatsapp",
                }
                messages.append(message)
            except Exception as e:
                print(f"EXCEPTION ({type(e)}) - {e}")

        # If no WhatsApp messages found, try iOS formats
        if not messages:
            for pattern in ios_patterns:
                matches = re.finditer(pattern, content, re.DOTALL | re.MULTILINE)
                for match in matches:
                    timestamp_str, sender, text = match.groups()

                    try:
                        timestamp = self._parse_ios_timestamp(timestamp_str)

                        message = {
                            "timestamp": timestamp.isoformat() if timestamp else None,
                            "sender": sender.strip(),
                            "text": text.strip(),
                            "platform": "ios",
                        }
                        messages.append(message)
                    except Exception as e:
                        print(f"EXCEPTION ({type(e)}) - {e}")

                if messages:  # If we found messages with this pattern, break
                    break

        return messages

    def _parse_xml_messages(self, file_path: Path) -> List[Dict]:
        """Parse XML format messages (some Android backups)."""
        messages = []

        try:
            tree = ET.parse(file_path)
            root = tree.getroot()

            # Handle different XML structures
            message_elements = root.findall(".//message") or root.findall(".//sms")

            for msg_elem in message_elements:
                message = {
                    "timestamp": self._parse_xml_timestamp(msg_elem.get("date")),
                    "sender": msg_elem.get("contact_name")
                    or msg_elem.get("address")
                    or msg_elem.get("from"),
                    "text": msg_elem.get("body") or msg_elem.text or "",
                    "platform": "android",
                }

                if message["text"]:  # Only add if there's actual text content
                    messages.append(message)

        except ET.ParseError as e:
            raise ValueError(f"Invalid XML format: {e}")

        return messages

    def _parse_db_messages(self, file_path: Path) -> List[Dict]:
        """Parse SQLite database messages (iOS Messages app, Android)."""
        messages = []

        try:
            conn = sqlite3.connect(file_path)
            cursor = conn.cursor()

            # Try to identify the schema (iOS vs Android)
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [table[0] for table in cursor.fetchall()]

            if "message" in tables:
                # iOS Messages database
                query = """
                SELECT
                    datetime(date/1000000000 + 978307200, 'unixepoch') as timestamp,
                    handle.id as sender,
                    text,
                    is_from_me
                FROM message
                LEFT JOIN handle ON message.handle_id = handle.ROWID
                WHERE text IS NOT NULL
                ORDER BY date
                """

                cursor.execute(query)
                for row in cursor.fetchall():
                    timestamp_str, sender, text, is_from_me = row

                    message = {
                        "timestamp": timestamp_str,
                        "sender": "Me" if is_from_me else (sender or "Unknown"),
                        "text": text,
                        "platform": "ios_db",
                    }
                    messages.append(message)

            elif "sms" in tables:
                # Android SMS database
                query = """
                SELECT
                    datetime(date/1000, 'unixepoch') as timestamp,
                    address as sender,
                    body as text,
                    type
                FROM sms
                WHERE body IS NOT NULL
                ORDER BY date
                """

                cursor.execute(query)
                for row in cursor.fetchall():
                    timestamp_str, sender, text, msg_type = row

                    message = {
                        "timestamp": timestamp_str,
                        "sender": "Me" if msg_type == 2 else (sender or "Unknown"),
                        "text": text,
                        "platform": "android_db",
                    }
                    messages.append(message)

            conn.close()

        except sqlite3.Error as e:
            raise ValueError(f"Database error: {e}")

        return messages

    def _normalize_message(self, msg_data: Union[Dict, List]) -> Optional[Dict]:
        """Normalize message data to standard format."""
        if isinstance(msg_data, dict):
            # Extract timestamp
            timestamp = None
            for time_key in ["timestamp", "date", "time", "created_at", "sent_at"]:
                if time_key in msg_data:
                    timestamp = self._parse_timestamp(msg_data[time_key])
                    break

            # Extract sender
            sender = None
            for sender_key in ["sender", "from", "author", "contact", "name"]:
                if sender_key in msg_data:
                    sender = str(msg_data[sender_key])
                    break

            # Extract text
            text = None
            for text_key in ["text", "content", "message", "body"]:
                if text_key in msg_data:
                    text = str(msg_data[text_key])
                    break

            if text:  # Only return if there's text content
                return {
                    "timestamp": timestamp.isoformat() if timestamp else None,
                    "sender": sender or "Unknown",
                    "text": text,
                    "platform": msg_data.get("platform", "unknown"),
                }

        return None

    def _normalize_message_from_csv(self, row: Dict) -> Optional[Dict]:
        """Normalize CSV row to standard message format."""
        # Map common CSV column names
        timestamp = None
        for time_col in ["Date", "Timestamp", "Time", "date", "timestamp", "time"]:
            if time_col in row and row[time_col]:
                timestamp = self._parse_timestamp(row[time_col])
                break

        sender = None
        for sender_col in [
            "From",
            "Sender",
            "Contact",
            "Name",
            "from",
            "sender",
            "contact",
        ]:
            if sender_col in row and row[sender_col]:
                sender = str(row[sender_col])
                break

        text = None
        for text_col in [
            "Message",
            "Text",
            "Content",
            "Body",
            "message",
            "text",
            "content",
        ]:
            if text_col in row and row[text_col]:
                text = str(row[text_col])
                break

        if text:
            return {
                "timestamp": timestamp.isoformat() if timestamp else None,
                "sender": sender or "Unknown",
                "text": text,
                "platform": "csv",
            }

        return None

    def _parse_timestamp(
        self, timestamp_str: Union[str, int, float]
    ) -> Optional[datetime]:
        """Parse timestamp from various formats."""
        if isinstance(timestamp_str, (int, float)):
            # Unix timestamp
            try:
                if timestamp_str > 1e10:  # Milliseconds
                    return datetime.fromtimestamp(timestamp_str / 1000)
                else:  # Seconds
                    return datetime.fromtimestamp(timestamp_str)
            except (ValueError, OSError):
                return None

        if isinstance(timestamp_str, str):
            # Try common datetime formats
            formats = [
                "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%dT%H:%M:%S",
                "%Y-%m-%d %H:%M:%S.%f",
                "%Y-%m-%dT%H:%M:%S.%fZ",
                "%d/%m/%Y, %H:%M:%S",
                "%m/%d/%Y %H:%M:%S",
                "%B %d, %Y at %I:%M %p",
                "%Y-%m-%d",
                "%d/%m/%Y",
                "%m/%d/%Y",
            ]

            for fmt in formats:
                try:
                    return datetime.strptime(timestamp_str, fmt)
                except ValueError:
                    continue

        return None

    def _parse_whatsapp_timestamp(self, timestamp_str: str) -> Optional[datetime]:
        """Parse WhatsApp specific timestamp formats."""
        # Remove brackets and extra whitespace
        timestamp_str = timestamp_str.strip("[]").strip()

        formats = [
            "%d/%m/%Y, %H:%M:%S",
            "%m/%d/%Y, %H:%M:%S",
            "%d/%m/%Y, %I:%M:%S %p",
            "%m/%d/%Y, %I:%M:%S %p",
            "%d/%m/%Y %H:%M:%S",
            "%m/%d/%Y %H:%M:%S",
        ]

        for fmt in formats:
            try:
                return datetime.strptime(timestamp_str, fmt)
            except ValueError:
                continue

        return None

    def _parse_ios_timestamp(self, timestamp_str: str) -> Optional[datetime]:
        """Parse iOS Messages timestamp formats."""
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%B %d, %Y at %I:%M %p",
            "%b %d, %Y at %I:%M %p",
        ]

        for fmt in formats:
            try:
                return datetime.strptime(timestamp_str, fmt)
            except ValueError:
                continue

        return None

    def _parse_xml_timestamp(self, timestamp_str: Optional[str]) -> Optional[str]:
        """Parse XML timestamp to ISO format."""
        if not timestamp_str:
            return None

        try:
            # Android timestamps are often in milliseconds
            timestamp = int(timestamp_str)
            if timestamp > 1e10:  # Milliseconds
                dt = datetime.fromtimestamp(timestamp / 1000)
            else:  # Seconds
                dt = datetime.fromtimestamp(timestamp)

            return dt.isoformat()
        except (ValueError, OSError):
            return None

    def export_to_json(self, messages: List[Dict], output_path: str) -> None:
        """Export parsed messages to JSON file."""
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(messages, f, indent=2, ensure_ascii=False)
