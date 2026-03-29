# main.py — Entry point for the receipt processor
# Run directly from CLI or import run() for programmatic use.

import argparse
import json
import sys
import os

# Ensure sibling modules are importable when running main.py directly
sys.path.insert(0, os.path.dirname(__file__))

from processor import process_receipt


def run(
    file_path: str,
    bill_country: str,
    company_country: str,
    category: str = None,
    pretty: bool = True,
) -> dict:
    """
    Programmatic entry point.

    Args:
        file_path:       Path to receipt image or PDF.
        bill_country:    Country where the bill was issued (employee input).
        company_country: Country the company is based in (system config).
        category:        Expense category (employee input, optional).
        pretty:          If True, prints formatted JSON to stdout.

    Returns:
        Result dict matching the output schema.
    """
    result = process_receipt(
        file_path=file_path,
        bill_country=bill_country,
        company_country=company_country,
        category=category,
    )

    if pretty:
        _print_result(result)

    return result


def _print_result(result: dict) -> None:
    """Print a human-friendly summary + full JSON output."""
    SEP = "─" * 52

    print(f"\n{SEP}")
    print("  RECEIPT PROCESSOR — RESULT")
    print(SEP)

    amt = result.get("amount", {})
    print(f"  Vendor          : {result.get('vendor') or '—'}")
    print(f"  Date            : {result.get('date') or '—'}")
    print(f"  Category        : {result.get('category') or '—'}")
    print(f"  Payment Method  : {result.get('payment_method') or '—'}")
    print(f"  Original Amount : {amt.get('original')} {amt.get('currency')}")

    if amt.get("converted") is not None and amt.get("currency") != amt.get("base_currency"):
        print(f"  Converted Amount: {amt.get('converted')} {amt.get('base_currency')}")
        print(f"  Exchange Rate   : 1 {amt.get('currency')} = {amt.get('exchange_rate')} {amt.get('base_currency')}")
    else:
        print(f"  Converted Amount: (same currency — no conversion needed)")

    conf = result.get("confidence", {})
    print(f"  Confidence      : amount={conf.get('amount')}, date={conf.get('date')}")

    warnings = result.get("warnings", [])
    if warnings:
        print(f"\n  ⚠  WARNINGS ({len(warnings)}):")
        for w in warnings:
            print(f"     • {w}")

    print(SEP)
    print("\n  Full JSON output:\n")
    print(json.dumps(result, indent=2))
    print()


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="main.py",
        description="Extract, parse, and convert a receipt image or PDF.",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  python main.py receipt.jpg --bill-country UAE --company-country India
  python main.py bill.pdf --bill-country "United States" --company-country Germany --category Travel
  python main.py scan.png --bill-country Japan --company-country India --category "Food & Beverage" --json-only
        """,
    )
    p.add_argument(
        "file",
        help="Path to the receipt image (JPEG, PNG, TIFF, WEBP) or PDF.",
    )
    p.add_argument(
        "--bill-country",
        required=True,
        metavar="COUNTRY",
        help='Country where the bill was issued.\nExamples: "UAE", "United States", "Germany"',
    )
    p.add_argument(
        "--company-country",
        required=True,
        metavar="COUNTRY",
        help='Country the company is based in.\nExamples: "India", "UK", "Singapore"',
    )
    p.add_argument(
        "--category",
        default=None,
        metavar="CATEGORY",
        help='Expense category (optional).\nExamples: "Travel", "Food & Beverage", "Accommodation"',
    )
    p.add_argument(
        "--json-only",
        action="store_true",
        help="Output raw JSON only (no summary header). Useful for piping.",
    )
    return p


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    # Validate file exists
    if not os.path.isfile(args.file):
        print(f"Error: file not found — '{args.file}'", file=sys.stderr)
        sys.exit(1)

    result = process_receipt(
        file_path=args.file,
        bill_country=args.bill_country,
        company_country=args.company_country,
        category=args.category,
    )

    if args.json_only:
        print(json.dumps(result, indent=2))
    else:
        _print_result(result)


if __name__ == "__main__":
    main()
