# 🔒 CloakPrompt CLI

[![PyPI version](https://badge.fury.io/py/cloakprompt.svg)](https://badge.fury.io/py/cloakprompt)

**Secure text redaction for LLM interactions**

CloakPrompt is a command-line tool that automatically detects and redacts sensitive information (API keys, passwords, emails, IPs, etc.) from text before sending it to Large Language Models (LLMs). This helps protect your privacy and security when using AI services.

## ✨ Features

- **Comprehensive Pattern Detection**: Pre-configured regex patterns for common sensitive data types
- **Multiple Input Sources**: Support for inline text, files, and stdin piping
- **Custom Configuration**: Extend or override default patterns with your own security rules
- **Rich Output**: Beautiful terminal interface with progress indicators and detailed reporting
- **Production Ready**: Well-tested, documented, and maintainable code
- **Privacy First**: No data is sent to external services - all processing happens locally

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/Kushagratandon12/cloakprompt-cli.git
cd cloakprompt-cli

# Recommended: install with uv (builds and links the CLI into .venv/bin)
uv sync

# Run the project CLI from the virtualenv (avoids an older global install on PATH)
uv run cloakprompt redact --text "my secret key is AKIA1234567890ABCDEF"

# Or activate the venv, then use cloakprompt directly
source .venv/bin/activate
cloakprompt --help
```

Alternative with pip:

```bash
pip install -e .
pip install -e ".[dev]"
```

### Basic Usage

```bash
# Redact inline text
cloakprompt redact --text "my secret key is AKIA1234567890ABCDEF"

# Redact a file
cloakprompt redact --file config.log

# Redact from stdin (piped input)
echo "secret data" | cloakprompt redact --stdin

# Use custom configuration
cloakprompt redact --file app.log --config security.yaml
```

## 📖 Detailed Usage

![img.png](document/image.png)

### Command Structure

```bash
cloakprompt redact [OPTIONS]
```

### Options

| Option | Short | Description |
|--------|-------|-------------|
| `--text TEXT` | `-t` | Text to redact (inline) |
| `--file PATH` | `-f` | File to redact |
| `--stdin` | | Read from stdin (piped input) |
| `--config PATH` | `-c` | Custom configuration file |
| `--verbose` | `-v` | Enable verbose logging |
| `--quiet` | `-q` | Suppress all output except errors |
| `--summary` | `-s` | Show pattern summary and exit |
| `--details` | `-d` | Show detailed redaction information |

### Examples

#### 1. Redact Inline Text

```bash
cloakprompt redact --text "My AWS key is AKIA1234567890ABCDEF and password is testing1204#"
```

**Output:**

```
🔒 CLOAKPROMPT
Secure text redaction for LLM interactions

✓ Redacted 2 sensitive items
My AWS key is <REDACT_AWS_ACCESS_KEY> and password is <REDACT_PASSWORD>
```

#### 2. Redact File Content

```bash
cloakprompt redact --file application.log
```

#### 3. Redact with Custom Configuration

```bash
cloakprompt redact --file config.yaml --config my-security-rules.yaml
```

#### 4. Redact from Stdin

```bash
cat sensitive.log | cloakprompt redact --stdin
```

#### 5. Show Pattern Summary

```bash
cloakprompt patterns
```

#### 6. Show Redaction Details

```bash
cloakprompt redact --text "secret data" --details
```

## 🌐 HTTP API (repository only)

The FastAPI server lives in this repo for local development and as a **Docker image on Docker Hub**. It is **not** included in the [PyPI](https://pypi.org/project/cloakprompt/) package (PyPI installs the CLI only). Clone the repo, install the `api` dependency group, then run the server—or use Docker below. It always uses the bundled pattern configuration (custom `--config` files are CLI-only).

```bash
uv sync --group api

# Start the server (defaults to 127.0.0.1:8000)
uv run python -m cloakprompt.api.main
# or: uv run uvicorn cloakprompt.api.app:create_app --factory --host 0.0.0.0 --port 8000
```

Interactive API docs use [Scalar](https://scalar.com) at `/docs` (OpenAPI schema at `/openapi.json`).

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Liveness check |
| `GET` | `/redact/patterns` | Pattern summary (`?include_regex=true` to include regexes) |
| `POST` | `/redact/redact` | Redact JSON `{"text": "...", "include_details": false}` |

```bash
curl -s -X POST http://localhost:8000/redact/redact \
  -H "Content-Type: application/json" \
  -d '{"text":"key=AKIA1234567890ABCDEF","include_details":true}'

curl -s "http://localhost:8000/redact/patterns"
```

### Docker

The API is published as a Docker image (not on PyPI). After a [GitHub Release](https://github.com/Kushagratandon12/cloakprompt-cli/releases), the workflow pushes to Docker Hub as `<your-dockerhub-user>/cloakprompt-api`.

```bash
docker pull <your-dockerhub-user>/cloakprompt-api:latest
docker run --rm -p 8000:8000 <your-dockerhub-user>/cloakprompt-api:latest
```

Build locally:

```bash
docker build -t cloakprompt-api:local .
docker run --rm -p 8000:8000 cloakprompt-api:local
```

OpenAPI docs: `http://localhost:8000/docs`. Override bind address/port with `CLOAKPROMPT_API_HOST` and `CLOAKPROMPT_API_PORT`.

**GitHub Actions:** add repository secrets `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` (Docker Hub → Account Settings → Security → New Access Token).

Notes:

- Responses never include the original matched secret values, only pattern names, positions and placeholders.
- Host and port come from `CLOAKPROMPT_API_HOST` and `CLOAKPROMPT_API_PORT`.
- There is no built-in authentication; run it on a private network or behind an authenticating proxy.

## 🛡️ Supported Patterns

CloakPrompt comes with pre-configured patterns for:

- **API Keys**: OpenAI, Google, Stripe, GitHub, Slack, etc.
- **AWS Credentials**: Access keys, secret keys
- **Database URLs**: PostgreSQL, MySQL, Redis, MongoDB, etc.
- **Tokens**: JWT, OAuth, Personal Access Tokens
- **Kubernetes**: Configs, secrets, service accounts
- **SSH Keys**: Private key files
- **Cloud Provider Keys**: Azure, GCP, DigitalOcean, etc.
- **PII**: Emails, phone numbers, IP addresses, credit cards
- **Generic Secrets**: Base64 encoded data, long random strings

## ⚙️ Configuration

### Default Configuration

The tool uses `cloakprompt/config/regex_cleanup.yaml` by default, which contains comprehensive patterns for common sensitive data types.

### Custom Configuration

Create your own `security.yaml` file to extend or override default patterns:

```yaml
# Example custom security.yaml
patterns:
  CUSTOM_PATTERNS:
    description: "Custom patterns for my organization"
    rules:
      - name: internal_api_key
        placeholder: <REDACT_INTERNAL_API_KEY>
        regex: '\binternal[_-]?api[_-]?key\s*[:=]\s*["'']?[A-Za-z0-9_\-]{20,}["'']?\b'
      
      - name: company_secret
        placeholder: <REDACT_COMPANY_SECRET>
        regex: '\bcompany[_-]?secret\s*[:=]\s*["'']?[A-Za-z0-9!@#$%^&*()_+=-]{8,}["'']?\b'
```

### Configuration Merging

Custom configurations are merged with the default configuration:

- New categories are added
- Existing rules are updated if they have the same name
- New rules are appended to existing categories

## 🏗️ Architecture

```
cloakprompt/
├── redaction.py        # Shared helpers used by CLI and API
├── cli/                # CLI entry point (Typer)
├── api/                # HTTP API (FastAPI; repo only, not on PyPI)
├── core/
│   ├── parser.py       # YAML configuration parser
│   └── redactor.py     # Text redaction engine
├── utils/
│   └── file_loader.py  # Input handling utilities
└── config/
    └── regex_cleanup.yaml  # Default patterns
```

### Core Components

- `ConfigParser`: Loads and merges YAML configuration files
- `TextRedactor`: Applies regex patterns to redact sensitive information
- `InputLoader`: Handles different input sources (text, file, stdin)
- `CLI`: Orchestrates the redaction process with rich terminal output

## 📦 Development

### Project Structure

```
├── cloakprompt/           # Main package
│   ├── __init__.py       # Package initialization
│   ├── redaction.py      # Shared helpers for CLI and API
│   ├── cli/              # CLI entry point
│   │   ├── __init__.py   # main()
│   │   └── app.py        # Typer commands
│   ├── api/              # HTTP API
│   │   ├── app.py        # create_app() and routes
│   │   ├── schemas.py    # Pydantic models
│   │   └── main.py       # `python -m cloakprompt.api.main`
│   ├── core/             # Core functionality
│   │   ├── __init__.py
│   │   ├── parser.py     # Configuration parser
│   │   └── redactor.py   # Text redactor
│   ├── utils/            # Utility functions
│   │   ├── __init__.py
│   │   └── file_loader.py # Input handling
│   └── config/           # Configuration files
│       └── regex_cleanup.yaml
├── pyproject.toml        # Project configuration and dependencies
├── setup.py              # Installation script (minimal, for backward compatibility)
└── README.md             # This file
```

### Adding New Patterns

1. Edit `cloakprompt/config/regex_cleanup.yaml`
2. Add new rules under appropriate categories
3. Test with sample data
4. Update documentation if needed

### Code Quality

The project uses:

- **Type hints** for better code quality
- **Comprehensive docstrings** for all functions
- **Logging** for debugging and monitoring
- **Error handling** for robust operation
- **Unit tests** for reliability

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/Kushagratandon12/cloakprompt-cli/issues)
- **Documentation**: [GitHub README](https://github.com/Kushagratandon12/cloakprompt-cli#readme)

**Created by [Kushagra Tandon](https://github.com/Kushagratandon12)**

LLM Security | Prompt Redaction | AI Tools Developer

## 🔒 Security

- All processing happens locally - no data is sent to external services
- Regex patterns are designed to catch common sensitive data formats
- Custom configurations allow organization-specific security rules
- The tool is open source for transparency and community review

---

**Built with ❤️ for privacy and security in AI interactions**