"""Hashing utilities for data fingerprinting."""

import hashlib
import json


def hash_string(value, algorithm="sha256"):
    """Hash a string value."""
    h = hashlib.new(algorithm)
    h.update(str(value).encode("utf-8"))
    return h.hexdigest()


def hash_dict(data, algorithm="sha256"):
    """Hash a dictionary by serializing to sorted JSON."""
    serialized = json.dumps(data, sort_keys=True, default=str)
    return hash_string(serialized, algorithm)


def hash_row(row, columns=None):
    """Hash a DataFrame row or dict."""
    if hasattr(row, "to_dict"):
        data = row.to_dict()
    else:
        data = dict(row)

    if columns:
        data = {k: v for k, v in data.items() if k in columns}

    return hash_dict(data)


def hash_dataframe(df, columns=None):
    """Generate a hash for an entire DataFrame."""
    import pandas as pd
    if columns:
        df = df[columns]
    content = pd.util.hash_pandas_object(df).values.tobytes()
    h = hashlib.sha256(content)
    return h.hexdigest()


def fingerprint(value):
    """Generate a short fingerprint for a value."""
    full_hash = hash_string(value)
    return full_hash[:12]
