"""Command-line interface for cloakprompt."""

from cloakprompt.cli.app import app


def main():
    """
    Main entry point.
    """
    app()


__all__ = ["app", "main"]
