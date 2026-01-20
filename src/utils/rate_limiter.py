"""
Rate limiting utilities for API endpoints.
Prevents abuse of free tier API.
"""

import os
import time
import logging
from collections import defaultdict
from typing import Dict, Tuple
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Simple in-memory rate limiter for free tier API.
    Tracks requests per IP address with minute and hour windows.
    """

    def __init__(
        self,
        per_minute: int = 10,
        per_hour: int = 50,
    ):
        """
        Initialize rate limiter.

        Args:
            per_minute: Max requests per minute per IP
            per_hour: Max requests per hour per IP
        """
        self.per_minute = int(os.getenv("RATE_LIMIT_PER_MINUTE", per_minute))
        self.per_hour = int(os.getenv("RATE_LIMIT_PER_HOUR", per_hour))

        # Track requests: {ip: [(timestamp, count), ...]}
        self.minute_requests: Dict[str, list] = defaultdict(list)
        self.hour_requests: Dict[str, list] = defaultdict(list)

        logger.info(
            f"Rate limiter initialized: {self.per_minute}/min, {self.per_hour}/hour"
        )

    def _clean_old_requests(self, ip: str):
        """Remove expired request records."""
        now = time.time()
        minute_ago = now - 60
        hour_ago = now - 3600

        # Clean minute window
        self.minute_requests[ip] = [
            (ts, count) for ts, count in self.minute_requests[ip] if ts > minute_ago
        ]

        # Clean hour window
        self.hour_requests[ip] = [
            (ts, count) for ts, count in self.hour_requests[ip] if ts > hour_ago
        ]

    def _get_request_count(self, ip: str, window: str) -> int:
        """Get total request count for IP in given window."""
        requests = (
            self.minute_requests[ip] if window == "minute" else self.hour_requests[ip]
        )
        return sum(count for _, count in requests)

    def check_rate_limit(self, ip: str) -> Tuple[bool, Dict[str, any]]:
        """
        Check if request from IP is within rate limits.

        Args:
            ip: Client IP address

        Returns:
            Tuple of (allowed: bool, info: dict)
            info contains: remaining_minute, remaining_hour, reset_minute, reset_hour
        """
        self._clean_old_requests(ip)

        # Count requests in each window
        minute_count = self._get_request_count(ip, "minute")
        hour_count = self._get_request_count(ip, "hour")

        # Check limits
        minute_allowed = minute_count < self.per_minute
        hour_allowed = hour_count < self.per_hour

        allowed = minute_allowed and hour_allowed

        # Calculate reset times
        now = time.time()
        reset_minute = int(now + 60)
        reset_hour = int(now + 3600)

        info = {
            "allowed": allowed,
            "remaining_minute": max(0, self.per_minute - minute_count),
            "remaining_hour": max(0, self.per_hour - hour_count),
            "reset_minute": reset_minute,
            "reset_hour": reset_hour,
            "limit_minute": self.per_minute,
            "limit_hour": self.per_hour,
        }

        if not allowed:
            if not minute_allowed:
                logger.warning(
                    f"Rate limit exceeded for {ip}: {minute_count}/{self.per_minute} per minute"
                )
            if not hour_allowed:
                logger.warning(
                    f"Rate limit exceeded for {ip}: {hour_count}/{self.per_hour} per hour"
                )

        return allowed, info

    def record_request(self, ip: str):
        """Record a request from IP."""
        now = time.time()
        self.minute_requests[ip].append((now, 1))
        self.hour_requests[ip].append((now, 1))

        logger.debug(f"Recorded request from {ip}")

    def get_stats(self, ip: str) -> Dict[str, int]:
        """Get current usage stats for IP."""
        self._clean_old_requests(ip)

        return {
            "requests_last_minute": self._get_request_count(ip, "minute"),
            "requests_last_hour": self._get_request_count(ip, "hour"),
            "limit_per_minute": self.per_minute,
            "limit_per_hour": self.per_hour,
        }


# Global rate limiter instance
_rate_limiter = None


def get_rate_limiter() -> RateLimiter:
    """Get or create the global rate limiter instance."""
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter()
    return _rate_limiter
