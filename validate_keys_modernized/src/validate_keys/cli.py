"""Command-line interface for the API key validator."""

import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone

from .config import DEFAULT_RATE_LIMIT, DEFAULT_REDACT_KEEP, DEFAULT_SUMMARY_LOG
from .validators import dispatch_validation

logger = logging.getLogger(__name__)


def main() -> None:
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(description="Safe API key validator (dry-run default).")
    parser.add_argument("input", help="input file with one key per line")
    parser.add_argument("--run", action="store_true", help="actually perform network checks (default is dry-run)")
    parser.add_argument("--rate", type=float, default=DEFAULT_RATE_LIMIT, help="seconds between requests")
    parser.add_argument("--out", default=None, help="JSONL output file (default stdout)")
    parser.add_argument("--redact-keep", type=int, default=DEFAULT_REDACT_KEEP, help="how many chars to keep when redacting")
    args = parser.parse_args()

    # Configure logging
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

    rate_limit = max(0.0, float(args.rate))

    if not os.path.isfile(args.input):
        logger.error("Input file not found: %s", args.input)
        sys.exit(2)

    outfh = open(args.out, "w") if args.out else sys.stdout
    summary = {
        "total": 0,
        "valid": 0,
        "services": {},
        "start": datetime.now(timezone.utc).isoformat()
    }

    try:
        with open(args.input, "r", encoding="utf-8") as fh:
            for line in fh:
                key = line.strip()
                if not key or key.startswith("#"):
                    continue
                summary["total"] += 1
                result = dispatch_validation(key, run=args.run)
                svc = result.service
                summary["services"].setdefault(svc, {"count": 0, "valid": 0})
                summary["services"][svc]["count"] += 1
                if result.valid:
                    summary["valid"] += 1
                    summary["services"][svc]["valid"] += 1
                outfh.write(json.dumps({
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "result": result.__dict__
                }) + "\n")
                outfh.flush()
                time.sleep(rate_limit)
    except Exception as e:
        logger.error("Error processing input file: %s", e)
        sys.exit(1)
    finally:
        if args.out:
            outfh.close()

    summary["end"] = datetime.now(timezone.utc).isoformat()
    try:
        with open(DEFAULT_SUMMARY_LOG, "a", encoding="utf-8") as slog:
            slog.write(json.dumps(summary) + "\n")
    except Exception as e:
        logger.warning("Failed to write summary log: %s", e)

    logger.info("Done. Summary written to %s", DEFAULT_SUMMARY_LOG)
    if args.out:
        logger.info("Results JSONL written to %s", args.out)


if __name__ == "__main__":
    main()
