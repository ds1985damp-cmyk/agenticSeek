# Deployment and Migration Instructions

## Prerequisites

- Python 3.8+
- pip
- Virtual environment (recommended)

## Installation

### Development Installation

```bash
# Clone or download the project
cd validate_keys_modernized

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .
```

### Production Installation

```bash
# Install from local package
pip install /path/to/validate_keys_modernized

# Or if published to PyPI
pip install validate-keys
```

## Configuration

### Environment Variables

Set these for enhanced functionality:

```bash
export TWILIO_AUTH_TOKEN=your_twilio_auth_token
```

### Rate Limiting

Adjust rate limits based on your use case:

```bash
# Conservative (default)
validate-keys input.txt --rate 1.0

# Faster for trusted sources
validate-keys input.txt --rate 0.1
```

## Usage Examples

### Basic Validation

```bash
# Dry-run (recommended first)
validate-keys keys.txt

# With network checks
validate-keys keys.txt --run

# Custom output
validate-keys keys.txt --run --out results.jsonl
```

### Batch Processing

```bash
# Process multiple files
for file in batch1.txt batch2.txt; do
    validate-keys "$file" --run --out "results_$(basename "$file" .txt).jsonl"
done
```

### Monitoring

```bash
# Watch summary log
tail -f validate_keys_summary.log

# Count validations
grep '"total"' validate_keys_summary.log | tail -1
```

## Migration from Original Script

### Step 1: Backup

```bash
cp validate_keys.py validate_keys.py.backup
```

### Step 2: Install New Version

```bash
# Install the modernized package
pip install -e /path/to/validate_keys_modernized
```

### Step 3: Update Commands

Replace:
```bash
python validate_keys.py input.txt --run
```

With:
```bash
validate-keys input.txt --run
```

### Step 4: Verify Output

Compare outputs to ensure compatibility:

```bash
# Old version
python validate_keys.py input.txt --run --out old_results.jsonl

# New version
validate-keys input.txt --run --out new_results.jsonl

# Compare
diff old_results.jsonl new_results.jsonl
```

## Docker Deployment

### Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY . .
RUN pip install -e .

ENTRYPOINT ["validate-keys"]
```

### Build and Run

```bash
# Build
docker build -t validate-keys .

# Run
docker run --rm -v $(pwd):/data validate-keys /data/keys.txt --run
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Validate Keys
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    - name: Install dependencies
      run: |
        pip install -e ".[dev]"
    - name: Run tests
      run: pytest
    - name: Validate sample keys
      run: |
        echo "AKIAIOSFODNN7EXAMPLE" > test_keys.txt
        validate-keys test_keys.txt
```

## Security Considerations

### Network Access

- Use dry-run mode in development
- Limit `--run` to trusted environments
- Monitor network traffic for sensitive data

### Key Management

- Never store real keys in version control
- Use environment variables for auth tokens
- Rotate keys regularly

### Logging

- Review summary logs for anomalies
- Redact logs before sharing
- Secure log file permissions

## Troubleshooting

### Common Issues

1. **Import errors**: Ensure package is installed with `pip install -e .`
2. **Permission denied**: Check file permissions on input/output files
3. **Rate limiting errors**: Increase `--rate` value or check network connectivity
4. **AWS CLI not found**: Install AWS CLI or use dry-run mode

### Debug Mode

```bash
# Enable debug logging
export PYTHONPATH=/path/to/validate_keys_modernized/src
python -c "import logging; logging.basicConfig(level=logging.DEBUG); from validate_keys.cli import main; main()"
```

## Performance Tuning

### For Large Datasets

```bash
# Increase rate limit for faster processing
validate-keys large_file.txt --run --rate 0.05

# Process in chunks
split -l 100 large_file.txt chunk_
for chunk in chunk_*; do
    validate-keys "$chunk" --run --out "results_$chunk.jsonl"
done
```

### Memory Usage

- Process files line-by-line (already implemented)
- No large data structures kept in memory
- Suitable for files of any size

## Monitoring and Maintenance

### Health Checks

```bash
# Test with known good/bad keys
echo -e "AKIAIOSFODNN7EXAMPLE\ninvalid" > test_keys.txt
validate-keys test_keys.txt --run
```

### Log Rotation

```bash
# Rotate summary log
mv validate_keys_summary.log validate_keys_summary.log.$(date +%Y%m%d)
```

### Updates

```bash
# Update dependencies
pip install -e . --upgrade

# Run tests after updates
pytest
```

This deployment guide ensures smooth transition and reliable operation of the modernized key validation system.
