"""Shared application metadata used by the runtime UI."""

APP_NAME = "PayPT"
APP_VERSION = "0.1.0"


def main_window_title(extra: str = "") -> str:
    """Return the standard main window title with optional suffix text."""
    base = f"{APP_NAME} v{APP_VERSION} — Expense Tracker"
    return f"{base} {extra}".rstrip()
