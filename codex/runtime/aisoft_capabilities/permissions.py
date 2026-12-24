"""Fixed source/output ceilings; task authorization remains with the caller.

No command line flag, environment variable or source text grants permission.
The internal permission value is also used by isolated boundary tests.
"""
from dataclasses import dataclass
from pathlib import PurePosixPath
import re
import unicodedata


class QueryRefused(ValueError):
    """No source contents or private object identity in public errors."""


def safe_path(value):
    if not isinstance(value, str) or not value or len(value) > 1024:
        raise QueryRefused('unsafe source')
    p = PurePosixPath(value)
    if (p.is_absolute() or any(c in value for c in '\\\x00\n\r\t')
            or any(part in ('..', '.git') for part in p.parts)
            or str(p) != value or any(unicodedata.category(c) in ('Cc', 'Cf') for c in value)):
        raise QueryRefused('unsafe source')
    return value


def safe_label(value, limit=160):
    """Labels are navigation, never verbatim arbitrary document excerpts."""
    if (not isinstance(value, str) or len(value) > limit or
            re.search(r'https?://|@|/Users/|/home/|token|password|secret', value, re.I)):
        return None
    if any(unicodedata.category(c) in ('Cc', 'Cf') for c in value) or any(c in value for c in '<>`\\'):
        return None
    return value


@dataclass(frozen=True)
class Permission:
    read: bool = True
    model: bool = True
    retain: bool = True
    disclose: bool = True

    def require(self):
        if not all((self.read, self.model, self.retain, self.disclose)):
            raise QueryRefused('source unavailable for this channel')
