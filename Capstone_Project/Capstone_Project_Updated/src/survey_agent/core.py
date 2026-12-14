"""Canonical identities and explicit UTC time handling shared by modules."""

from datetime import datetime, timezone
import hashlib
import json
import re

LABEL = "SYNTHETIC DATA - demonstration only"
METRICS = ("eligible_invitations", "completed_responses", "completion_rate",
           "satisfaction_valid_responses", "satisfaction_mean")
REGIONS = ("north", "south", "east", "west")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def utc(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        raise ValueError("Expected a canonical UTC timestamp")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def stamp(value):
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def month_shift(value, months):
    index = value.year * 12 + value.month - 1 + months
    year, month = divmod(index, 12)
    return value.replace(year=year, month=month + 1, day=1)
