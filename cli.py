"""Command-line interface."""

import argparse
from pathlib import Path

from markdown_link_doctor.checker import check_directory


def main():
    parser = argparse.ArgumentParser(
        description="Find broken links in Markdown files."
    )

    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Directory to scan",
    )

    parser.add_argument(
        "--external",
        action="store_true",
        help="Check external HTTP and HTTPS links",
    )

    parser.add_argument(
        "--timeout",
        type=int,
        default=5,
        help="External request timeout in seconds",
    )

    args = parser.parse_args()
    directory = Path(args.directory).resolve()

    if not directory.is_dir():
        parser.error("Directory does not exist.")

    if args.timeout < 1:
        parser.error("Timeout must be at least 1 second.")

    issues = check_directory(
        directory,
        check_external=args.external,
        timeout=args.timeout,
    )

    if issues:
        print(f"\nFound {len(issues)} issue(s):\n")

        for issue in issues:
            print(f"File: {issue.file}")
            print(f"Link: {issue.link}")
            print(f"Problem: {issue.message}\n")

        raise SystemExit(1)

    print("No broken links found! ✓")


if __name__ == "__main__":
    main()
