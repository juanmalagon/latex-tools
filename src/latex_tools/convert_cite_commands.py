"""Convert natbib citation commands to basic LaTeX commands.

This module converts \\citep and \\citet to basic \\cite, \\citeauthor,
and \\citeyear commands for compatibility with plain LaTeX.
"""

import argparse
import re
from pathlib import Path


def convert_cite_commands(input_tex_path: str, output_tex_path: str = "") -> None:
    """Convert citep and citet commands to basic LaTeX cite commands.

    Converts:
    - \\citep{key} -> \\cite{key}
    - \\citet{key} -> \\citeauthor{key} (\\citeyear{key})

    Args:
        input_tex_path: Path to input .tex file.
        output_tex_path: Path for the output file. If empty, saves as
            '{original_stem}_cite.tex'.
    """
    with open(input_tex_path, "r", encoding="utf-8") as f:
        tex_content = f.read()

    # Determine output path if not provided
    if not output_tex_path:
        input_path = Path(input_tex_path)
        output_tex_path = str(
            input_path.with_name(f"{input_path.stem}_cite{input_path.suffix}")
        )

    # Replacement patterns
    citep_pattern = re.compile(r"\\citep\{([^}]*)\}")
    citet_pattern = re.compile(r"\\citet\{([^}]*)\}")

    # Perform replacements
    modified_content = tex_content
    modified_content = citep_pattern.sub(r"\\cite{\1}", modified_content)
    modified_content = citet_pattern.sub(
        r"\\citeauthor{\1} (\\citeyear{\1})", modified_content
    )

    # Write to output file
    with open(output_tex_path, "w", encoding="utf-8") as f:
        f.write(modified_content)

    print(f"Converted citation commands in {input_tex_path}")
    print(f"Saved as {output_tex_path}")


def main() -> None:
    """Command-line entry point for converting citation commands."""
    parser = argparse.ArgumentParser(
        description="Convert \\citep and \\citet commands to basic \\cite commands."
    )
    parser.add_argument("input", help="Input .tex file")
    parser.add_argument(
        "-o", "--output", help="Output .tex file (default: {input}_cite.tex)"
    )
    args = parser.parse_args()
    convert_cite_commands(args.input, args.output or "")


if __name__ == "__main__":
    main()