# Example Data Files

This directory contains sample data files to help you test Digital Life Wrapped.

## Included Sample Files

### 📱 sample_messages.json
- Example message data showing various conversation patterns
- Includes timestamps, senders, and message content
- Covers different emotions and life events throughout 2025
- Format: JSON array with message objects

### 🗺️ sample_locations.json
- Sample location data from various US cities
- Includes GPS coordinates, timestamps, and place names
- Demonstrates travel patterns across the year
- Format: JSON array with location objects

## Testing the Application

Use these sample files to test Digital Life Wrapped:

```bash
# Test with sample messages only
python main.py --messages examples/sample_messages.json --output test_output

# Test with sample locations only
python main.py --locations examples/sample_locations.json --output test_output

# Test with both sample files
python main.py \
  --messages examples/sample_messages.json \
  --locations examples/sample_locations.json \
  --output test_output
```

## Expected Output

With the sample data, you should see insights like:

- **Messages**: 17 total messages analyzed
- **Sentiment**: Positive overall mood (sample messages are mostly upbeat)
- **Vocabulary**: Variety of words and expressions
- **Locations**: 12 different cities visited
- **Travel Distance**: Calculated distances between locations
- **Seasonal Patterns**: Activity distributed throughout the year

## Adding Your Own Test Data

### Creating Test Messages
Create a JSON file with this structure:

```json
[
  {
    "timestamp": "2025-01-01T12:00:00Z",
    "sender": "Me",
    "text": "Your message content here",
    "platform": "test"
  }
]
```

### Creating Test Locations
Create a JSON file with this structure:

```json
[
  {
    "timestamp": "2025-01-01T12:00:00Z",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "place_name": "New York City",
    "source": "test"
  }
]
```

### Creating Test Documents
Simply create text files (.txt), markdown files (.md), or Word documents (.docx) in a folder and point the `--documents` parameter to that folder.

## Privacy Note

These sample files contain only fictional data created for testing purposes. No real personal information is included.

When creating your own test data:
- Use fictional names and content
- Avoid including real personal information
- Consider using randomized timestamps and locations
- Remove any sensitive content before testing