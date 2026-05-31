"""Sort BibTeX entries by author and year.

This module provides functions to sort BibTeX bibliography entries
alphabetically by author and then by year (most recent first).
"""

import argparse
import re
from typing import Any, Dict, List


def parse_bib_entry(entry: str) -> Dict[str, Any]:
    """Parse a single BibTeX entry and extract author and year.

    Args:
        entry: A string containing a single BibTeX entry.

    Returns:
        A dictionary with keys 'author', 'year', and 'entry'.
    """
    # Extract just the entry body (after @type{key,)
    author_match = re.search(r"author\s*=\s*\{([^}]*)\}", entry, re.IGNORECASE)
    year_match = re.search(r"year\s*=\s*\{([^}]*)\}", entry, re.IGNORECASE)

    author = author_match.group(1) if author_match else ""
    year = int(year_match.group(1)) if year_match else 0

    return {"author": author, "year": year, "entry": entry}


def sort_bib_entries(bib_content: str) -> str:
    """Sort BibTeX entries by author and then by year (most recent first).

    Args:
        bib_content: The full content of a .bib file as a string.

    Returns:
        The same content with entries sorted alphabetically by author,
        and within the same author, by year in descending order.
    """
    entries: List[str] = bib_content.split("\n@")
    parsed_entries: List[Dict[str, Any]] = [
        parse_bib_entry("@" + entry) for entry in entries if entry.strip()
    ]

    sorted_entries = sorted(parsed_entries, key=lambda x: (x["author"], -x["year"]))

    return "\n@".join(entry["entry"] for entry in sorted_entries)


def sort_bib_file(input_file: str, output_file: str) -> None:
    """Read a .bib file, sort the entries, and write to a new .bib file.

    Args:
        input_file: Path to the input .bib file.
        output_file: Path where the sorted .bib file will be saved.
    """
    with open(input_file, "r", encoding="utf-8") as file:
        bib_content = file.read()

    sorted_content = sort_bib_entries(bib_content)

    with open(output_file, "w", encoding="utf-8") as file:
        file.write(sorted_content)

    print(f"Sorted bibliography saved to {output_file}")


def main() -> None:
    """Command-line entry point for sorting BibTeX files."""
    parser = argparse.ArgumentParser(
        description="Sort BibTeX entries by author and year (most recent first)."
    )
    parser.add_argument("input", help="Input .bib file")
    parser.add_argument("output", help="Output .bib file")
    args = parser.parse_args()
    sort_bib_file(args.input, args.output)


if __name__ == "__main__":
    main()