#!/usr/bin/env python3
"""
CLI entry point for cloakprompt.

A command-line tool for redacting sensitive information from text before sending to LLMs.
"""

import logging
import os
from typing import Optional

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from cloakprompt import __version__
from cloakprompt.redaction import create_redactor, redact as redact_text
from cloakprompt.utils.file_loader import InputLoader
from cloakprompt.utils.utils import setup_logging, print_banner, print_summary

# Initialize Typer app
app = typer.Typer(name="cloakprompt",
                  help="Redact sensitive information from text before sending to LLMs",
                  add_completion=False)

# Initialize Rich console
console = Console()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@app.command()
def redact(
    text: Optional[str] = typer.Option(None, "--text", "-t", help="Text to redact"),
    file: Optional[str] = typer.Option(None, "--file", "-f", help="File to redact"),
    stdin: bool = typer.Option(False, "--stdin", help="Read from stdin"),
    config: Optional[str] = typer.Option(None, "--config", "-c", help="Custom configuration file"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose logging"),
    quiet: bool = typer.Option(False, "--quiet", "-q", help="Suppress all output except errors"),
    summary: bool = typer.Option(False, "--summary", "-s", help="Show pattern summary and exit"),
    details: bool = typer.Option(True, "--details", "-d", help="Show detailed redaction information")
):
    """
    Redact sensitive information from text, files, or stdin.

    Examples:
        cloakprompt redact --text "my secret key is AKIA1234567890ABCDEF"
        cloakprompt redact --file config.log
        echo "secret data" | cloakprompt redact --stdin
        cloakprompt redact --file app.log --config security.yaml
    """
    try:
        setup_logging(verbose, quiet)

        if not quiet:
            print_banner(console)

        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                      console=console, disable=quiet) as progress:
            progress.add_task("Initializing redactor...", total=None)
            redactor = create_redactor()

        if summary:
            if not quiet:
                print_summary(console, redactor, config)
            return

        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                          console=console, disable=quiet) as progress:
                progress.add_task("Loading input...", total=None)
                input_text = InputLoader.load_input(text=text, file_path=file, use_stdin=stdin)
        except Exception as e:
            console.print(f"[red]Error loading input: {e}[/red]")
            raise typer.Exit(1)

        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                          console=console, disable=quiet) as progress:
                progress.add_task("Redacting sensitive information...", total=None)
                result = redact_text(redactor, input_text, config_path=config, include_details=details)
        except Exception as e:
            console.print(f"[red]Error during redaction: {e}[/red]")
            raise typer.Exit(1)

        redacted_text = result['redacted_text']
        redactions = result['redactions']
        total_redactions = result['total_redactions']

        if file is not None:
            file_name, file_extension = os.path.splitext(file)
            with open(f"{file_name}_redacted{file_extension}", 'w', encoding='utf-8') as output_file:
                output_file.write(redacted_text)

        if not quiet:
            if total_redactions > 0:
                console.print(f"[green]✓ Redacted {total_redactions} sensitive items[/green]")
            else:
                console.print("[yellow]ℹ No sensitive information found[/yellow]")

        if not quiet and not file:
            logger.info(f"Redacted {total_redactions} sensitive items from text")
            print(redacted_text)
        elif file and not quiet:
            print(f'Redaction completed successfully. Check the directory {os.path.dirname(file_name)}.')
        else:
            print(redacted_text)

        if details and redactions and not quiet:
            console.print("\n[bold]Redaction Details:[/bold]")

            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Pattern", style="cyan")
            table.add_column("Position", style="green")
            table.add_column("Replacement", style="yellow")

            for redaction in redactions:
                position = f"{redaction['start_pos']}-{redaction['end_pos']}"
                table.add_row(
                    redaction['pattern_name'],
                    position,
                    redaction['replacement']
                )

            console.print(table)

    except typer.Exit:
        raise
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user[/yellow]")
        raise typer.Exit(130)
    except Exception as e:
        if not quiet:
            console.print(f"[red]Unexpected error: {e}[/red]")
        logger.exception("Unexpected error occurred")
        raise typer.Exit(1)


@app.command()
def patterns(
    config: Optional[str] = typer.Option(None, "--config", "-c", help="Custom configuration file"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose logging")):
    """
    Show available redaction patterns.
    """
    try:
        setup_logging(verbose)
        print_banner(console)
        print_summary(console, create_redactor(), config)

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def version():
    """
    Show version information.
    """
    console.print(f"🔒 CloakPrompt v{__version__}")
    console.print("Secure text redaction")
