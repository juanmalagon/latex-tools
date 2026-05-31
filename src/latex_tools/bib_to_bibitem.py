"""Convert BibTeX entries to \\bibitem format.

This module converts .bib files to LaTeX \\bibitem format, preserving
special characters and LaTeX commands. Supports article, book, and
other entry types.
"""

import argparse
import re
from typing import Dict, List, Optional


def bib_to_bibitem(bib_file_path: str, output_tex_path: str) -> None:
    """Convert a .bib file to \\bibitem format for use in thebibliography environments.

    Args:
        bib_file_path: Path to input .bib file.
        output_tex_path: Path to output .tex file.
    """
    with open(bib_file_path, "r", encoding="utf-8") as f:
        bib_content = f.read()

    # Pattern to match BibTeX entries (handles multi-line entries)
    entry_pattern = re.compile(
        r"@(\w+)\{([^,]+),\s*((?:[^{]|\{[^{]*\})*)", re.DOTALL
    )

    # Field patterns that preserve content inside curly braces
    field_patterns: Dict[str, re.Pattern] = {
        "author": re.compile(
            r"author\s*=\s*(\{[^}]*\}|\"[^\"]*\")", re.IGNORECASE
        ),
        "year": re.compile(r"year\s*=\s*(\{[^}]*\}|\"[^\"]*\")", re.IGNORECASE),
        "title": re.compile(
            r"title\s*=\s*(\{[^}]*\}|\"[^\"]*\")", re.IGNORECASE
        ),
        "journal": re.compile(
            r"journal\s*=\s*(\{[^}]*\}|\"[^\"]*\")", re.IGNORECASE
        ),
        "volume": re.compile(
            r"volume\s*=\s*(\{[^}]*\}|\"[^\"]*\")", re.IGNORECASE
        ),
        "number": re.compile(
            r"number\s*=\s*(\{[^}]*\}|\"[^\"]*\")", re.IGNORECASE
        ),
        "pages": re.compile(
            r"pages\s*=\s*(\{[^}]*\}|\"[^\"]*\")", re.IGNORECASE
        ),
        "publisher": re.compile(
            r"publisher\s*=\s*(\{[^}]*\}|\"[^\"]*\")", re.IGNORECASE
        ),
    }

    entries: List[str] = []

    def get_field(entry_fields: str, field_name: str) -> Optional[str]:
        """Extract a field value from entry fields."""
        match = field_patterns[field_name].search(entry_fields)
        if match:
            content = match.group(1)
            # Remove outer quotes or braces but preserve inner ones
            if (content.startswith("{") and content.endswith("}")) or (
                content.startswith('"') and content.endswith('"')
            ):
                content = content[1:-1]
            return content
        return None

    # Process each entry
    for match in entry_pattern.finditer(bib_content):
        entry_type = match.group(1).lower()
        entry_key = match.group(2).strip()
        entry_fields = match.group(3)

        author = get_field(entry_fields, "author")
        year = get_field(entry_fields, "year")
        title = get_field(entry_fields, "title")
        journal = get_field(entry_fields, "journal")
        volume = get_field(entry_fields, "volume")
        number = get_field(entry_fields, "number")
        pages = get_field(entry_fields, "pages")
        publisher = get_field(entry_fields, "publisher")

        # Format authors
        author_str = author if author else "Unknown"
        author_str = re.sub(r"\s+and\s+", " and ", author_str)

        # Format year
        year_str = year if year else "n.d."

        # Format title
        title_str = title if title else "Untitled"

        # Format based on entry type
        if entry_type == "article":
            journal_str = journal if journal else "Unknown Journal"
            volume_str = volume if volume else "?"
            number_str = f"({number})" if number else ""
            pages_str = pages if pages else "?"

            entry_str = (
                f"\\bibitem[{{{author_str}({year_str})}}]{{{entry_key}}}\n"
                f"{author_str} ({year_str}).\n"
                f"\\newblock {title_str}.\n"
                f"\\newblock \\emph{{{journal_str}}}, "
                f"{volume_str}{number_str}:{pages_str}."
            )
        elif entry_type == "book":
            publisher_str = publisher if publisher else "Unknown Publisher"

            entry_str = (
                f"\\bibitem[{{{author_str}({year_str})}}]{{{entry_key}}}\n"
                f"{author_str} ({year_str}).\n"
                f"\\newblock {title_str}.\n"
                f"\\newblock {publisher_str}."
            )
        else:  # Default format for other types
            entry_str = (
                f"\\bibitem[{{{author_str}({year_str})}}]{{{entry_key}}}\n"
                f"{author_str} ({year_str}).\n"
                f"\\newblock {title_str}."
            )

        entries.append(entry_str)

    # Write to output file
    with open(output_tex_path, "w", encoding="utf-8") as f:
        f.write(f"% Generated from {bib_file_path}\n")
        f.write(
            "% This file contains special characters and LaTeX commands"
            " - keep utf-8 encoding\n\n"
        )
        f.write("\\begin{thebibliography}{}\n\n")
        f.write("\n\n".join(entries))
        f.write("\n\n\\end{thebibliography}\n")

    print(f"Converted {len(entries)} entries to {output_tex_path}")


def main() -> None:
    """Command-line entry point for converting BibTeX to bibitem format."""
    parser = argparse.ArgumentParser(
        description="Convert a .bib file to \\bibitem format for LaTeX."
    )
    parser.add_argument("input", help="Input .bib file")
    parser.add_argument("output", help="Output .tex file")
    args = parser.parse_args()
    bib_to_bibitem(args.input, args.output)


if __name__ == "__main__":
    main()