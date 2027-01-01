"""The app's own exceptions. Each has a message for the user; the api layer turns them into HTTP answers."""
from __future__ import annotations


class AppError(Exception):
    """The base of every error of the app: its message can be shown to the user."""


class SettingMissing(AppError):
    """An environment variable the app needs isn't set."""

    def __init__(self, name: str) -> None:
        super().__init__(f"The setting {name} is missing: set it in the environment (locally, in .env).")
        self.name = name
