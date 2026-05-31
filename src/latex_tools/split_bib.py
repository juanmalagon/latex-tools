"""Split BibTeX files into smaller or categorized subsets.

This module provides two main functionalities:
1. Split a .bib file into cited and non-cited references based on a .tex file.
2. Split a large .bib file into multiple smaller .bib files.
"""

import argparse
import os
import re
from typing import List, Set

import bibtexparser


def extract_citations(tex_file: str) -> Set[str]:
    """Extract citation keys from a LaTeX file.

    Supports common citation commands: \\cite, \\citep, \\citet,
    \\autocite, \\footcite, \\textcite.

    Args:
        tex_file: Path to a .tex file.

    Returns:
        A set of unique citation keys found in the file.
    """
    citation_keys: Set[str] = set()
    citation_patterns = [
        re.compile(r"\\cite\{(.*?)\}"),
        re.compile(r"\\citep\{(.*?)\}"),
        re.compile(r"\\citet\{(.*?)\}"),
        re.compile(r"\\autocite\{(.*?)\}"),
        re.compile(r"\\footcite\{(.*?)\}"),
        re.compile(r"\\textcite\{(.*?)\}"),
    ]

    with open(tex_file, "r", encoding="utf-8") as file:
        content = file.read()
        for pattern in citation_patterns:
            matches = pattern.findall(content)
            for match in matches:
                citation_keys.update(match.split(","))

    return {key.strip() for key in citation_keys}


def split_by_citation(
    bib_file: str, cited_keys: Set[str], output_prefix: str = "references"
) -> None:
    """Split a BibTeX file into cited and non-cited references.

    Args:
        bib_file: Path to the input .bib file.
        cited_keys: Set of citation keys that are cited in the document.
        output_prefix: Prefix for output files. Defaults to "references".
    """
    with open(bib_file, "r", encoding="utf-8") as file:
        bib_database = bibtexparser.load(file)

    cited_entries: List = []
    non_cited_entries: List = []

    for entry in bib_database.entries:
        if entry["ID"] in cited_keys:
            cited_entries.append(entry)
        else:
            non_cited_entries.append(entry)

    cited_file = f"{output_prefix}_cited.bib"
    non_cited_file = f"{output_prefix}_non_cited.bib"

    with open(cited_file, "w", encoding="utf-8") as file:
        bib_database.entries = cited_entries
        bibtexparser.dump(bib_database, file)

    with open(non_cited_file, "w", encoding="utf-8") as file:
        bib_database.entries = non_cited_entries
        bibtexparser.dump(bib_database, file)

    print(f"Created '{cited_file}' ({len(cited_entries)} entries)")
    print(f"Created '{non_cited_file}' ({len(non_cited_entries)} entries)")


def split_by_size(input_file: str, max_entries: int = 20) -> None:
    """Split a .bib file into multiple .bib files with a maximum number of entries.

    Args:
        input_file: Path to the input .bib file.
        max_entries: Maximum number of entries per output file. Defaults to 20.
    """
    with open(input_file, "r", encoding="utf-8") as file:
        bib_content = file.read()

    entries = bib_content.split("\n@")
    entries = [
        "@" + entry for entry in entries if entry.strip()
    ]  # Re-add '@' to each entry

    base_name, _ = os.path.splitext(input_file)

    for i in range(0, len(entries), max_entries):
        chunk = entries[i : i + max_entries]
        output_file = f"{base_name}_{i // max_entries + 1:02d}.bib"

        with open(output_file, "w", encoding="utf-8") as file:
            file.write("\n".join(chunk))

        print(f"Created: {output_file} ({len(chunk)} entries)")


def main() -> None:
    """Command-line entry point for splitting BibTeX files."""
    parser = argparse.ArgumentParser(
        description="Split BibTeX files by citation status or by size."
    )
    subparsers = parser.add_subparsers(dest="command", help="Sub-command help")

    # Sub-command: split by citation
    parser_cite = subparsers.add_parser(
        "by-citation", help="Split into cited and non-cited references"
    )
    parser_cite.add_argument("tex_file", help="Input LaTeX file (e.g., main.tex)")
    parser_cite.add_argument("bib_file", help="Input BibTeX file (e.g., references.bib)")
    parser_cite.add_argument(
        "--output-prefix",
        default="references",
        help="Prefix for output files (default: references)",
    )

    # Sub-command: split by size
    parser_size = subparsers.add_parser(
        "by-size", help="Split a large .bib file into smaller files"
    )
    parser_size.add_argument("bib_file", help="Input BibTeX file")
    parser_size.add_argument(
        "--max-entries",
        type=int,
        default=20,
        help="Maximum entries per file (default: 20)",
    )

    args = parser.parse_args()

    if args.command == "by-citation":
        cited_keys = extract_citations(args.tex_file)
        split_by_citation(args.bib_file, cited_keys, args.output_prefix)
    elif args.command == "by-size":
        split_by_size(args.bib_file, args.max_entries)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()