from __future__ import annotations

import argparse
import json
from datetime import date, timedelta
from pathlib import Path

from subgen.core.commercial import build_activation_code, build_license_payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a local SubGen license file or activation code.")
    parser.add_argument("--customer", required=True, help="Customer or buyer name")
    parser.add_argument("--machine", required=True, help="Target machine code")
    parser.add_argument("--edition", default="pro", help="Edition name, default is pro")
    parser.add_argument("--note", default="", help="Optional note")
    parser.add_argument("--output", help="Optional output path, e.g. buyer.subgenlic")
    parser.add_argument("--print-code", action="store_true", help="Print activation code to stdout")
    expires_group = parser.add_mutually_exclusive_group(required=True)
    expires_group.add_argument("--expires", help="Expiry date in YYYY-MM-DD")
    expires_group.add_argument("--days", type=int, help="Valid for N days from today")
    expires_group.add_argument("--months", type=int, help="Valid for N months from today (30 days per month)")
    return parser.parse_args()


def resolve_expiry(args: argparse.Namespace) -> str:
    if args.expires:
        return args.expires
    if args.days is not None:
        if args.days <= 0:
            raise ValueError("--days must be greater than 0")
        return (date.today() + timedelta(days=args.days - 1)).isoformat()
    if args.months is not None:
        if args.months <= 0:
            raise ValueError("--months must be greater than 0")
        return (date.today() + timedelta(days=args.months * 30 - 1)).isoformat()
    raise ValueError("One of --expires, --days, or --months is required")


def main() -> int:
    args = parse_args()
    expires_at = resolve_expiry(args)
    payload = build_license_payload(
        customer=args.customer,
        expires_at=expires_at,
        machine_code=args.machine,
        edition=args.edition,
        note=args.note,
    )

    if args.output:
        output = Path(args.output)
        output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"License written to: {output}")

    if args.print_code or not args.output:
        print(build_activation_code(payload))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
