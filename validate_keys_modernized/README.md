# Validate Keys

A safe, modular API key validator for multiple services with dry-run support.

## Features

- **Multi-service support**: Validates keys for AWS, GitHub, Slack, Stripe, Twilio, Dropbox, and Google APIs
- **Dry-run mode**: Test without making network requests (default)
- **Rate limiting**: Configurable delays between requests
- **Honeytoken detection**: Identifies potential canary tokens
- **Security-focused**: Redacts sensitive information in logs and outputs
- **Modular design**: Clean separation of concerns for maintainability

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Dry-run validation (default)
validate-keys input.txt

# Actual validation with network checks
validate-keys input.txt --run

# Custom rate limiting and output
validate-keys input.txt --run --rate 2.0 --out results.jsonl
```

## Input Format

Input file should contain one key per line. Lines starting with `#` are ignored.

Example:
```
AKIAIOSFODNN7EXAMPLE
ghp_1234567890abcdef
xoxb-1234567890-abcdef
```

## Output

Results are output as JSONL to stdout or specified file, with a summary log appended to `validate_keys_summary.log`.

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black src/
```

## Security Notes

- Keys are redacted in all outputs and logs
- Dry-run mode prevents accidental network exposure
- Honeytoken detection helps identify test/trap keys
- No sensitive data is stored or transmitted unnecessarily
