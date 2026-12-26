"""
Shared redaction helpers used by both the CLI and the HTTP API.

The API always uses the bundled configuration; only the CLI passes a custom config path.
"""

from typing import Any, Dict, Optional

from cloakprompt.core.parser import ConfigParser
from cloakprompt.core.redactor import TextRedactor


def create_redactor() -> TextRedactor:
    """
    Build a redactor from the bundled configuration.

    Returns:
        Ready-to-use TextRedactor
    """
    return TextRedactor(ConfigParser())


def redact(redactor: TextRedactor, text: str, *, config_path: Optional[str] = None,
           include_details: bool = False) -> Dict[str, Any]:
    """
    Redact text and return the result without exposing matched secret values.

    Args:
        redactor: Redactor instance to use
        text: Input text to redact
        config_path: Optional path to a custom YAML configuration file
        include_details: Whether to include per-match redaction details

    Returns:
        Dictionary with redacted_text, total_redactions and redactions
    """
    result = redactor.redact_with_details(text, config_path)
    redactions = [
        {
            'pattern_name': item['pattern_name'],
            'start_pos': item['start_pos'],
            'end_pos': item['end_pos'],
            'replacement': item['replacement'],
        }
        for item in result['redactions']
    ] if include_details else []

    return {
        'redacted_text': result['redacted_text'],
        'total_redactions': result['total_redactions'],
        'redactions': redactions,
    }


def list_patterns(redactor: TextRedactor, *, config_path: Optional[str] = None,
                  include_regex: bool = False) -> Dict[str, Any]:
    """
    Summarize available redaction patterns.

    Args:
        redactor: Redactor instance to use
        config_path: Optional path to a custom YAML configuration file
        include_regex: Whether to include raw regex strings

    Returns:
        Dictionary with total_patterns, categories and patterns
    """
    summary = redactor.get_pattern_summary(config_path)
    patterns = []
    for detail in summary['pattern_details']:
        pattern = {
            'name': detail['name'],
            'category': detail['category'],
            'description': detail['description'],
            'placeholder': detail['placeholder'],
        }
        if include_regex:
            pattern['regex'] = detail['regex']
        patterns.append(pattern)

    return {
        'total_patterns': summary['total_patterns'],
        'categories': summary['categories'],
        'patterns': patterns,
    }
