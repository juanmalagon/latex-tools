#!/usr/bin/env python3
"""
Standardize LaTeX indentation based on section depth and environment nesting.

Rules:
- Preamble (before \\begin{document}): 0 indentation
- \\begin{document}, \\end{document}, \\begin{frontmatter}, \\end{frontmatter}: 0 indentation
- Frontmatter content: 1 tab
- \\section, \\appendix: 0 indentation (sets section depth = 1)
- \\subsection: 1 tab (sets section depth = 2)
- \\subsubsection: 2 tabs (sets section depth = 3)
- Body text at current section depth
- Environment content gets +1 tab per nesting level
"""

import argparse
import re
import sys


def fix_indentation(input_path: str, output_path: str | None = None) -> str:
    """Read a LaTeX file, fix its indentation, and write the result.

    Args:
        input_path: Path to the input .tex file.
        output_path: Optional path for the output. If None, appends
            ``_fixed`` before the extension (e.g. ``paper_fixed.tex``).

    Returns:
        The processed text content.

    """
    with open(input_path, "r") as f:
        lines = f.readlines()

    sec_depth = -1  # -1 = preamble, 0 = document body, 1+ = sections
    env_stack: list[str] = []
    in_preamble = True
    in_frontmatter = False
    new_lines: list[str] = []

    for line in lines:
        stripped = line.strip()

        # Preserve blank lines
        if not stripped:
            new_lines.append("")
            continue

        # Detect \begin{document}
        if stripped.startswith("\\begin{document}"):
            in_preamble = False
            sec_depth = 0
            new_lines.append(stripped)
            continue

        # Detect \end{document}
        if stripped.startswith("\\end{document}"):
            new_lines.append(stripped)
            continue

        # Detect \begin{frontmatter} / \end{frontmatter}
        if stripped.startswith("\\begin{frontmatter}"):
            in_frontmatter = True
            new_lines.append(stripped)
            continue

        if stripped.startswith("\\end{frontmatter}"):
            in_frontmatter = False
            new_lines.append(stripped)
            continue

        # Detect section commands (which reset environment stack)
        if stripped.startswith("\\section") or stripped.startswith("\\appendix"):
            sec_depth = 1
            env_stack = []
            new_lines.append(stripped)
            continue

        if stripped.startswith("\\subsection"):
            sec_depth = 2
            env_stack = []
            new_lines.append("\t" + stripped)
            continue

        if stripped.startswith("\\subsubsection"):
            sec_depth = 3
            env_stack = []
            new_lines.append("\t\t" + stripped)
            continue

        # For all other lines, use environment-aware indentation
        is_begin = (
            stripped.startswith("\\begin{")
            and not stripped.startswith("\\begin{document}")
            and not stripped.startswith("\\begin{frontmatter}")
        )
        is_end = (
            stripped.startswith("\\end{")
            and not stripped.startswith("\\end{document}")
            and not stripped.startswith("\\end{frontmatter}")
        )

        # Compute base depth
        if in_preamble:
            base_depth = 0
        elif in_frontmatter:
            base_depth = 1
        elif sec_depth == 0:
            base_depth = 0
        else:
            base_depth = sec_depth  # 1, 2, or 3

        if is_begin:
            # \begin line: depth before pushing the new environment
            indent = base_depth + len(env_stack)
            new_lines.append("\t" * indent + stripped)
            # Extract environment name and push
            m = re.search(r"\\begin\{(\*?\w+)\*?\}", stripped)
            if m:
                env_stack.append(m.group(1))
            else:
                env_stack.append("unknown")

        elif is_end:
            # \end line: depth while the environment is still on the stack
            indent = base_depth + len(env_stack) - 1
            new_lines.append("\t" * indent + stripped)
            # Pop the environment
            if env_stack:
                env_stack.pop()
            else:
                print(
                    f"WARNING: unmatched \\end at line {len(new_lines)+1}: {stripped[:60]}",
                    file=sys.stderr,
                )

        else:
            # Regular content
            indent = base_depth + len(env_stack)
            new_lines.append("\t" * indent + stripped)

    output = "\n".join(new_lines)

    if output_path is None:
        output_path = _default_output_path(input_path)

    with open(output_path, "w") as f:
        f.write(output)

    print(f"Done. Processed {len(lines)} lines.", file=sys.stderr)
    print(f"Final sec_depth={sec_depth}, remaining env_stack={env_stack}", file=sys.stderr)

    return output


def _default_output_path(input_path: str) -> str:
    """Append ``_fixed`` before the file extension."""
    if "." in input_path:
        base, ext = input_path.rsplit(".", 1)
        return f"{base}_fixed.{ext}"
    return f"{input_path}_fixed"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fix indentation in a LaTeX document based on section depth and environment nesting.",
    )
    parser.add_argument("input", help="Path to the input .tex file")
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Path for the output file (default: <input>_fixed.tex)",
    )
    args = parser.parse_args()
    fix_indentation(args.input, args.output)


if __name__ == "__main__":
    main()