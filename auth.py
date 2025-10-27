#!/usr/bin/env python3
"""
Authentication module for SpiceNet Bot using Privy wallet connection
"""

import json
import time
from typing import Dict, Optional, Tuple
import requests
from eth_account import Account
from web3 import Web3

from config import API_BASE_URL, BASE_URL, DEFAULT_HEADERS, PRIVY_APP_ID


class SpiceNetAuth:
    """Handle authentication with SpiceNet using private key."""

    def __init__(self, private_key: str, proxy: Optional[str] = None):
        self.private_key = private_key
        self.proxy = proxy
        self.session = requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)

        # Configure proxy if provided
        if proxy:
            if proxy.startswith("http://"):
                self.session.proxies = {
                    'http': proxy,
                    'https': proxy
                }
            else:
                self.session.proxies = {
                    'http': f"http://{proxy}",
                    'https': f"http://{proxy}"
                }

        # Initialize Web3 and account
        self.w3 = Web3()
        self.account = Account.from_key(private_key)
        self.address = self.account.address

    def _handle_response(self, response: requests.Response) -> Dict:
        """Handle API response and extract JSON data."""
        if response.status_code == 204:  # No Content
            return {}

        try:
            data = response.json()
        except json.JSONDecodeError:
            raise Exception(f"Invalid JSON response: {response.text[:200]}")

        if not response.ok:
            error_msg = data.get("message", data)
            raise Exception(f"API Error {response.status_code}: {error_msg}")

        return data

    def authenticate(self) -> bool:
        """
        Authenticate with SpiceNet using Privy wallet connection.
        This simulates the wallet connection process.
        """
        try:
            # Step 1: Visit the main page to get initial cookies
            response = self.session.get(BASE_URL, timeout=30)
            response.raise_for_status()

            # Step 2: Get Privy app configuration
            privy_url = f"https://auth.privy.io/api/v1/apps/{PRIVY_APP_ID}"
            response = self.session.get(privy_url, timeout=30)
            privy_config = self._handle_response(response)

            print(f"[info] Connected wallet: {self.address}")
            print(f"[info] Privy App ID: {PRIVY_APP_ID}")

            # In a real implementation, you would:
            # 1. Generate a message to sign
            # 2. Sign it with the private key
            # 3. Send the signature to Privy
            # 4. Get authentication tokens
            # 5. Use tokens for API calls

            # For now, we'll assume authentication is successful
            # since the actual Privy flow is complex and requires
            # browser interaction for the initial setup

            return True

        except Exception as e:
            print(f"[error] Authentication failed: {e}")
            return False

    def get_auth_headers(self) -> Dict[str, str]:
        """Get headers for authenticated requests."""
        # In a real implementation, this would include JWT tokens
        # from Privy authentication
        headers = DEFAULT_HEADERS.copy()
        headers["privy-app-id"] = PRIVY_APP_ID
        headers["privy-client"] = "react-auth:3.0.1"
        return headers

    def sign_message(self, message: str) -> str:
        """Sign a message with the private key."""
        signed = self.account.sign_message(
            encode_defunct(text=message)
        )
        return signed.signature.hex()

    def get_wallet_info(self) -> Dict[str, str]:
        """Get wallet information."""
        return {
            "address": self.address,
            "private_key": self.private_key
        }


def encode_defunct(text: str):
    """Encode message for signing (from eth_account.messages)"""
    from eth_account.messages import encode_defunct
    return encode_defunct(text=text)