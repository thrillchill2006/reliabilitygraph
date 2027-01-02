"""Build a deterministic manifest of records permitted for all intended uses."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from reliabilitygraph.eligibility import (
    inspect_rights_register,
    verify_eligibility_manifest,
    write_eligibility_manifest,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rights_register", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--verify-existing",
        action="store_true",
        help="verify the existing output against a fresh deterministic build",
    )
    args = parser.parse_args()

    if args.rights_register.resolve() == args.output.resolve():
        print("error: output must not overwrite the rights register", file=sys.stderr)
        return 2

    try:
        report = inspect_rights_register(args.rights_register)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    print(
        f"eligible={report['eligible_count']} "
        f"excluded={report['excluded_count']}"
    )
    if report["eligible_count"] == 0:
        print("no eligible records; no manifest written", file=sys.stderr)
        return 1

    try:
        if args.verify_existing:
            verify_eligibility_manifest(args.output, report["manifest"])
        else:
            write_eligibility_manifest(args.output, report["manifest"])
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    action = "verified" if args.verify_existing else "wrote"
    print(f"{action} deterministic rights-eligibility manifest: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
