"""Communication interfaces (remote control, video stream)

Avoid hard import errors for optional deps in non-server test runs.
"""

try:
    from .remote import RemoteServer  # type: ignore
except Exception:  # pragma: no cover
    RemoteServer = None  # type: ignore

__all__ = ["RemoteServer"]
