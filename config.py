#!/usr/bin/env python3
"""
Configuration for SpiceNet Bot
"""

import os
from typing import List, Optional

# API Configuration
BASE_URL = "https://portal.spicenet.io"
API_BASE_URL = "https://portal-api.spicenet.io"
PRIVY_APP_ID = "cmdonap9700d3ky0jcrppiz4x"

# Default headers
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Origin": BASE_URL,
    "Referer": f"{BASE_URL}/",
    "Connection": "keep-alive",
}

# Challenge configuration
CHALLENGE_ID = 1
CHALLENGE_NAME = "spicenet"

def load_private_keys(file_path: str = "private_keys.txt") -> List[str]:
    """Load private keys from file."""
    keys = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    keys.append(line)
    except FileNotFoundError:
        # Try to load from wallets.json if private_keys.txt doesn't exist
        try:
            import json
            with open("../wallets.json", "r", encoding="utf-8") as f:
                wallets = json.load(f)
                for wallet in wallets:
                    if "private_key" in wallet:
                        keys.append(wallet["private_key"])
            print(f"[info] Loaded {len(keys)} private keys from wallets.json")
        except (FileNotFoundError, json.JSONDecodeError, KeyError):
            print(f"[warning] Private keys file '{file_path}' not found and wallets.json load failed.")
    return keys

def load_proxies(file_path: str = "proxy.txt") -> List[str]:
    """Load proxies from file."""
    proxies = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    proxies.append(line)
    except FileNotFoundError:
        print(f"[warning] Proxy file '{file_path}' not found.")
    return proxies

# Load configuration
PRIVATE_KEYS = load_private_keys()
PROXIES = load_proxies()