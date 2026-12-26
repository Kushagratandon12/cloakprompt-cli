"""HTTP API for cloakprompt (requires the ``api`` extra)."""

from cloakprompt.api.app import create_app

__all__ = ["create_app"]
