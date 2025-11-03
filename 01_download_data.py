#!/usr/bin/env python3
"""Download real social networks for replication"""
import urllib.request
import gzip
import os

os.makedirs('./data', exist_ok=True)

print("Downloading datasets...")
datasets = [
    ("http://snap.stanford.edu/data/email-Eu-core.txt.gz", "./data/email.txt.gz"),
    ("http://snap.stanford.edu/data/facebook_combined.txt.gz", "./data/facebook.txt.gz")
]

for url, path in datasets:
    try:
        urllib.request.urlretrieve(url, path)
        print(f"✓ {path}")
    except Exception as e:
        print(f"✗ {path}: {e}")
        exit(1)

print("Download complete")
