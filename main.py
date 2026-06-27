"""
IIoT Telemetry Normalizer — Daikibo Industrials
================================================
Unifies two legacy telemetry formats into a single canonical schema
for downstream analytics and monitoring pipelines.

Formats supported:
  - Format 1: Flat structure with slash-delimited location string
              and epoch-millisecond timestamp (int).
  - Format 2: Nested device object with ISO 8601 UTC timestamp string
              and top-level location fields.

Target schema defined in: data-result.json

Client  : Daikibo Industrials / Deloitte Australia
"""

import json
import unittest
import datetime


# ---------------------------------------------------------------------------
# Load test fixtures
# ---------------------------------------------------------------------------
with open("./data-1.json", "r", encoding="utf-8") as f:
    jsonData1 = json.load(f)
with open("./data-2.json", "r", encoding="utf-8") as f:
    jsonData2 = json.load(f)
with open("./data-result.json", "r", encoding="utf-8") as f:
    jsonExpectedResult = json.load(f)


# ---------------------------------------------------------------------------
# Format converters
# ---------------------------------------------------------------------------

def convertFromFormat1(jsonObject):
    """
    Convert a Format 1 telemetry payload to the unified schema.

    Format 1 encodes location as a slash-delimited string:
        "country/city/area/factory/section"
    Timestamp is already in milliseconds since Unix epoch (int).

    Args:
        jsonObject (dict): Raw telemetry payload in Format 1.

    Returns:
        dict: Unified telemetry payload matching data-result.json schema.

    Raises:
        ValueError: If the location string does not contain exactly 5 segments.
        KeyError:   If a required field is missing from the payload.
    """
    location_str = jsonObject.get("location", "")
    location_parts = location_str.split("/")

    if len(location_parts) != 5:
        raise ValueError(
            f"Expected 5 location segments, got {len(location_parts)}: '{location_str}'"
        )

    return {
        "deviceID":   jsonObject["deviceID"],
        "deviceType": jsonObject["deviceType"],
        "timestamp":  jsonObject["timestamp"],
        "location": {
            "country": location_parts[0],
            "city":    location_parts[1],
            "area":    location_parts[2],
            "factory": location_parts[3],
            "section": location_parts[4],
        },
        "data": {
            "status":      jsonObject["operationStatus"],
            "temperature": jsonObject["temp"],
        },
    }


def convertFromFormat2(jsonObject):
    """
    Convert a Format 2 telemetry payload to the unified schema.

    Format 2 nests device info under a 'device' key and uses an ISO 8601
    UTC timestamp string. Location fields are top-level keys.

    Args:
        jsonObject (dict): Raw telemetry payload in Format 2.

    Returns:
        dict: Unified telemetry payload matching data-result.json schema.

    Raises:
        ValueError: If the timestamp string does not match the expected format.
        KeyError:   If a required field is missing from the payload.
    """
    # Convert ISO 8601 UTC string → milliseconds since Unix epoch
    dt = datetime.datetime.strptime(jsonObject["timestamp"], "%Y-%m-%dT%H:%M:%S.%fZ")
    dt = dt.replace(tzinfo=datetime.timezone.utc)          # mark explicitly as UTC
    timestamp = round(dt.timestamp() * 1000)               # seconds → ms

    return {
        "deviceID":   jsonObject["device"]["id"],
        "deviceType": jsonObject["device"]["type"],
        "timestamp":  timestamp,
        "location": {
            "country": jsonObject["country"],
            "city":    jsonObject["city"],
            "area":    jsonObject["area"],
            "factory": jsonObject["factory"],
            "section": jsonObject["section"],
        },
        "data": jsonObject["data"],
    }


# ---------------------------------------------------------------------------
# Format registry & dispatcher
# ---------------------------------------------------------------------------

# Maps a format key to its converter function.
# To add support for a new telemetry format, register it here — no other
# code changes required.
FORMAT_REGISTRY = {
    "format1": convertFromFormat1,   # no 'device' key; flat location string
    "format2": convertFromFormat2,   # nested 'device'; ISO 8601 timestamp
}


def _detect_format(jsonObject):
    """
    Inspect a raw payload and return its format key.

    Detection logic:
      - Presence of a top-level 'device' key → Format 2
      - Otherwise                            → Format 1

    Args:
        jsonObject (dict): Raw telemetry payload.

    Returns:
        str: A key from FORMAT_REGISTRY.
    """
    if "device" in jsonObject:
        return "format2"
    return "format1"


def main(jsonObject):
    """
    Entry point: detect the input format and convert to the unified schema.

    Args:
        jsonObject (dict): Raw telemetry payload in any supported format.

    Returns:
        dict: Unified telemetry payload matching data-result.json schema.

    Raises:
        ValueError: If the format cannot be determined or conversion fails.
    """
    format_key = _detect_format(jsonObject)
    converter = FORMAT_REGISTRY.get(format_key)

    if converter is None:
        raise ValueError(
            f"Unrecognized telemetry format. Top-level keys: {list(jsonObject.keys())}"
        )

    return converter(jsonObject)


# ---------------------------------------------------------------------------
# Unit tests
# ---------------------------------------------------------------------------

class TestSolution(unittest.TestCase):
    """Automated tests verifying both conversion paths against the target schema."""

    def test_sanity(self):
        """Round-trip the expected result through JSON serialization."""
        result = json.loads(json.dumps(jsonExpectedResult))
        self.assertEqual(result, jsonExpectedResult)

    def test_dataType1(self):
        """Format 1 (flat, slash-delimited location) should match the target schema."""
        result = main(jsonData1)
        self.assertEqual(result, jsonExpectedResult, "Converting from Format 1 failed")

    def test_dataType2(self):
        """Format 2 (nested device, ISO 8601 timestamp) should match the target schema."""
        result = main(jsonData2)
        self.assertEqual(result, jsonExpectedResult, "Converting from Format 2 failed")


if __name__ == "__main__":
    unittest.main()
