#!/usr/bin/env python3
"""
SpiceNet Bot - Automated daily check-in, quest completion, and reward claiming
"""

import argparse
import json
import sys
import time
from datetime import datetime, timedelta
from typing import List, Optional

from auth import SpiceNetAuth
from api import SpiceNetAPI
from config import PRIVATE_KEYS, PROXIES


class SpiceNetBot:
    """Main bot class for SpiceNet automation."""

    def __init__(self, private_key: str, proxy: Optional[str] = None):
        self.private_key = private_key
        self.proxy = proxy
        self.auth = SpiceNetAuth(private_key, proxy)
        self.api = None

    def initialize(self) -> bool:
        """Initialize the bot with authentication."""
        print(f"[info] Initializing bot for wallet: {self.auth.address}")
        if self.proxy:
            print(f"[info] Using proxy: {self.proxy}")

        if not self.auth.authenticate():
            print("[error] Authentication failed")
            return False

        self.api = SpiceNetAPI(self.auth)
        print("[success] Bot initialized successfully")
        return True

    def perform_daily_checkin(self) -> bool:
        """Perform daily check-in."""
        try:
            print("[info] Checking daily check-in status...")
            status = self.api.check_daily_checkin_status()

            if status["available"]:
                print("[info] Daily check-in available, performing check-in...")
                result = self.api.perform_daily_checkin()

                if result["success"]:
                    print("[success] Daily check-in completed successfully")
                    return True
                else:
                    print(f"[error] Daily check-in failed: {result.get('message', 'Unknown error')}")
                    return False
            else:
                print("[info] Daily check-in already completed today")
                return True

        except Exception as e:
            print(f"[error] Daily check-in error: {e}")
            return False

    def complete_quests(self) -> bool:
        """Complete all available quests."""
        try:
            print("[info] Checking for available quests...")
            available_quests = self.api.get_available_quests()

            if not available_quests:
                print("[info] No available quests found")
                return True

            print(f"[info] Found {len(available_quests)} available quests")

            results = self.api.complete_all_available_quests()
            successful = sum(1 for r in results if r.get("success", False))
            failed = len(results) - successful

            print(f"[info] Quest completion results: {successful} successful, {failed} failed")

            if failed > 0:
                print("[warning] Some quests failed to complete")

            return successful > 0 or failed == 0

        except Exception as e:
            print(f"[error] Quest completion error: {e}")
            return False

    def claim_rewards(self) -> bool:
        """Claim available rewards."""
        try:
            print("[info] Attempting to claim rewards...")
            result = self.api.claim_rewards()

            if result["success"]:
                print("[success] Rewards claimed successfully")
                return True
            else:
                print(f"[error] Reward claiming failed: {result.get('message', 'Unknown error')}")
                return False

        except Exception as e:
            print(f"[error] Reward claiming error: {e}")
            return False

    def run_daily_routine(self) -> bool:
        """Run the complete daily routine: check-in, quests, and rewards."""
        print(f"\n{'='*50}")
        print(f"Starting daily routine for {self.auth.address}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*50}")

        success = True

        # Daily check-in
        if not self.perform_daily_checkin():
            success = False

        # Complete quests
        if not self.complete_quests():
            success = False

        # Claim rewards
        if not self.claim_rewards():
            success = False

        print(f"\n{'='*50}")
        if success:
            print("[success] Daily routine completed successfully")
        else:
            print("[warning] Daily routine completed with some issues")
        print(f"{'='*50}\n")

        return success

    def run_continuous(self, interval_hours: int = 24):
        """Run the bot continuously with specified interval."""
        print(f"[info] Starting continuous mode with {interval_hours} hour intervals")

        while True:
            try:
                self.run_daily_routine()

                # Wait for next interval
                next_run = datetime.now() + timedelta(hours=interval_hours)
                print(f"[info] Next run scheduled for: {next_run.strftime('%Y-%m-%d %H:%M:%S')}")

                # Sleep until next run (with 1-minute checks to allow graceful shutdown)
                sleep_seconds = interval_hours * 3600
                time.sleep(min(sleep_seconds, 60))  # Sleep in 1-minute intervals

            except KeyboardInterrupt:
                print("\n[info] Bot stopped by user")
                break
            except Exception as e:
                print(f"[error] Unexpected error in continuous mode: {e}")
                time.sleep(300)  # Wait 5 minutes before retrying


def run_single_wallet(private_key: str, proxy: Optional[str] = None, continuous: bool = False):
    """Run bot for a single wallet."""
    bot = SpiceNetBot(private_key, proxy)

    if not bot.initialize():
        return False

    if continuous:
        bot.run_continuous()
    else:
        return bot.run_daily_routine()

    return True


def run_multi_wallet(continuous: bool = False):
    """Run bot for multiple wallets."""
    if not PRIVATE_KEYS:
        print("[error] No private keys found in private_keys.txt")
        return False

    print(f"[info] Found {len(PRIVATE_KEYS)} wallets to process")

    for i, private_key in enumerate(PRIVATE_KEYS):
        proxy = PROXIES[i] if i < len(PROXIES) else None

        print(f"\n[info] Processing wallet {i+1}/{len(PRIVATE_KEYS)}")
        success = run_single_wallet(private_key, proxy, continuous=False)

        if not success:
            print(f"[warning] Failed to process wallet {i+1}")

        # Small delay between wallets
        if i < len(PRIVATE_KEYS) - 1:
            time.sleep(2)

    return True


def main():
    parser = argparse.ArgumentParser(description="SpiceNet Automation Bot")
    parser.add_argument(
        "--private-key",
        help="Private key for single wallet mode"
    )
    parser.add_argument(
        "--proxy",
        help="Proxy to use (format: http://ip:port)"
    )
    parser.add_argument(
        "--continuous",
        action="store_true",
        help="Run in continuous mode (24-hour intervals)"
    )
    parser.add_argument(
        "--multi",
        action="store_true",
        help="Process multiple wallets from private_keys.txt"
    )

    args = parser.parse_args()

    try:
        if args.multi:
            run_multi_wallet(args.continuous)
        elif args.private_key:
            run_single_wallet(args.private_key, args.proxy, args.continuous)
        else:
            print("[error] Must specify either --private-key or --multi")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n[info] Bot stopped by user")
    except Exception as e:
        print(f"[error] Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()