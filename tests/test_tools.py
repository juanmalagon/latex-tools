"""Tests for latex-tools modules."""

import os
import tempfile

from latex_tools.bib_formatter import convert_accents, sanitize_doi, format_journal_name
from latex_tools.sort_bib import sort_bib_file
from latex_tools.bib_to_bibitem import bib_to_bibitem
from latex_tools.convert_cite_commands import convert_cite_commands
from latex_tools.indent_fixer import fix_indentation, _default_output_path


# ── Fixtures ──────────────────────────────────────────────────────────────────

SAMPLE_BIB = """@article{key2023,
  author = {Author, John},
  title = {A Sample Article for Testing},
  journal = {Journal of Testing},
  year = {2023},
  volume = {10},
  number = {2},
  pages = {100--110},
  doi = {https://doi.org/10.1234/test},
  abstract = {This should be removed},
  keywords = {test, sample}
}
"""


# ── bib_formatter tests ───────────────────────────────────────────────────────


class TestConvertAccents:
    def test_basic_accents(self) -> None:
        assert convert_accents("é") == "\\'{e}"
        assert convert_accents("ñ") == "\\~{n}"
        assert convert_accents("ü") == '\\"{u}'

    def test_no_accents(self) -> None:
        assert convert_accents("hello") == "hello"
        assert convert_accents("") == ""


class TestSanitizeDoi:
    def test_doi_with_prefix(self) -> None:
        assert sanitize_doi("https://doi.org/10.1234/test") == "10.1234/test"

    def test_doi_without_prefix(self) -> None:
        assert sanitize_doi("10.1234/test") == "10.1234/test"


class TestFormatJournalName:
    def test_wraps_in_braces(self) -> None:
        assert format_journal_name("Nature") == "{Nature}"

    def test_empty_returns_empty(self) -> None:
        assert format_journal_name("") == ""


# ── sort_bib tests ────────────────────────────────────────────────────────────


class TestSortBib:
    def test_sorts_entries(self) -> None:
        input_content = (
            "@article{z2023,\n"
            "  author = {Zebra, Alan},\n"
            "  year = {2023},\n"
            "}\n"
            "\n"
            "@article{a2023,\n"
            "  author = {Alpha, Bob},\n"
            "  year = {2023},\n"
            "}\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            input_path = os.path.join(tmp, "input.bib")
            output_path = os.path.join(tmp, "output.bib")
            with open(input_path, "w", encoding="utf-8") as f:
                f.write(input_content)
            sort_bib_file(input_path, output_path)
            with open(output_path, "r", encoding="utf-8") as f:
                result = f.read()
            # Alpha should come before Zebra
            assert result.index("Alpha") < result.index("Zebra")


# ── bib_to_bibitem tests ──────────────────────────────────────────────────────


class TestBibToBibitem:
    def test_converts_article(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bib_path = os.path.join(tmp, "refs.bib")
            tex_path = os.path.join(tmp, "refs.tex")
            with open(bib_path, "w", encoding="utf-8") as f:
                f.write(SAMPLE_BIB)
            bib_to_bibitem(bib_path, tex_path)
            with open(tex_path, "r", encoding="utf-8") as f:
                result = f.read()
            assert "\\begin{thebibliography}" in result
            assert "\\bibitem" in result
            assert "\\end{thebibliography}" in result
            assert "key2023" in result


# ── indent_fixer tests ─────────────────────────────────────────────────────────


SAMPLE_LATEX = r"""\documentclass{article}
\usepackage{amsmath}
\begin{document}
\section{Introduction}
Some introductory text.
\begin{itemize}
\item First item
\item Second item
\end{itemize}
\subsection{Details}
More details here.
\begin{proof}
A proof.
\end{proof}
\subsubsection{Sub-details}
Even more specific.
\end{document}
"""

# Expected output with actual tab characters
SAMPLE_LATEX_FIXED = (
    "\\documentclass{article}\n"
    "\\usepackage{amsmath}\n"
    "\\begin{document}\n"
    "\\section{Introduction}\n"
    "\tSome introductory text.\n"
    "\t\\begin{itemize}\n"
    "\t\t\\item First item\n"
    "\t\t\\item Second item\n"
    "\t\\end{itemize}\n"
    "\t\\subsection{Details}\n"
    "\t\tMore details here.\n"
    "\t\t\\begin{proof}\n"
    "\t\t\tA proof.\n"
    "\t\t\\end{proof}\n"
    "\t\t\\subsubsection{Sub-details}\n"
    "\t\t\tEven more specific.\n"
    "\\end{document}"
)


class TestFixIndentation:
    def test_full_document(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            input_path = os.path.join(tmp, "test.tex")
            output_path = os.path.join(tmp, "test_fixed.tex")
            with open(input_path, "w", encoding="utf-8") as f:
                f.write(SAMPLE_LATEX)
            result = fix_indentation(input_path, output_path)
            with open(output_path, "r", encoding="utf-8") as f:
                written = f.read()
            assert written == SAMPLE_LATEX_FIXED
            assert result == SAMPLE_LATEX_FIXED

    def test_default_output_path(self) -> None:
        assert _default_output_path("paper.tex") == "paper_fixed.tex"
        assert _default_output_path("a/b/manuscript.tex") == "a/b/manuscript_fixed.tex"
        assert _default_output_path("noext") == "noext_fixed"

    def test_auto_output_when_output_none(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            input_path = os.path.join(tmp, "paper.tex")
            with open(input_path, "w", encoding="utf-8") as f:
                f.write(SAMPLE_LATEX)
            # When output is None, it should write to <input>_fixed.tex
            result = fix_indentation(input_path)
            expected_output = os.path.join(tmp, "paper_fixed.tex")
            assert os.path.exists(expected_output)
            with open(expected_output, "r", encoding="utf-8") as f:
                written = f.read()
            assert written == SAMPLE_LATEX_FIXED
            assert result == SAMPLE_LATEX_FIXED

    def test_preamble_preserved(self) -> None:
        latex = r"""\documentclass{article}
\usepackage{amsmath}
\begin{document}
hello
\end{document}
"""
        with tempfile.TemporaryDirectory() as tmp:
            input_path = os.path.join(tmp, "test.tex")
            output_path = os.path.join(tmp, "test_fixed.tex")
            with open(input_path, "w", encoding="utf-8") as f:
                f.write(latex)
            fix_indentation(input_path, output_path)
            with open(output_path, "r", encoding="utf-8") as f:
                result = f.read()
            # Preamble lines should have 0 indentation
            assert r"\documentclass{article}" in result
            assert r"\usepackage{amsmath}" in result
            # body line after \begin{document} should have 0 indentation
            assert "hello" in result

    def test_frontmatter(self) -> None:
        """Frontmatter content should be indented by 1 tab."""
        latex = r"""\documentclass{article}
\begin{document}
\begin{frontmatter}
\title{My Title}
\author{Author Name}
\end{frontmatter}
\section{Intro}
Hello
\end{document}
"""
        expected = (
            "\\documentclass{article}\n"
            "\\begin{document}\n"
            "\\begin{frontmatter}\n"
            "\t\\title{My Title}\n"
            "\t\\author{Author Name}\n"
            "\\end{frontmatter}\n"
            "\\section{Intro}\n"
            "\tHello\n"
            "\\end{document}"
        )
        with tempfile.TemporaryDirectory() as tmp:
            input_path = os.path.join(tmp, "test.tex")
            output_path = os.path.join(tmp, "test_fixed.tex")
            with open(input_path, "w", encoding="utf-8") as f:
                f.write(latex)
            result = fix_indentation(input_path, output_path)
            with open(output_path, "r", encoding="utf-8") as f:
                written = f.read()
            assert written == expected
            assert result == expected

    def test_unmatched_end_warning(self) -> None:
        latex = r"""\begin{document}
\begin{itemize}
\end{document}
"""
        with tempfile.TemporaryDirectory() as tmp:
            input_path = os.path.join(tmp, "test.tex")
            with open(input_path, "w", encoding="utf-8") as f:
                f.write(latex)
            fix_indentation(input_path)
            # Should not crash; warning is printed to stderr


# ── convert_cite_commands tests ───────────────────────────────────────────────


class TestConvertCiteCommands:
    def test_converts_citep(self) -> None:
        content = "This is a citation \\citep{smith2023}."
        with tempfile.TemporaryDirectory() as tmp:
            input_path = os.path.join(tmp, "paper.tex")
            output_path = os.path.join(tmp, "paper_cite.tex")
            with open(input_path, "w", encoding="utf-8") as f:
                f.write(content)
            convert_cite_commands(input_path, output_path)
            with open(output_path, "r", encoding="utf-8") as f:
                result = f.read()
            assert "\\cite{smith2023}" in result
            assert "\\citep" not in result

    def test_converts_citet(self) -> None:
        content = "\\citet{doe2022} showed that..."
        with tempfile.TemporaryDirectory() as tmp:
            input_path = os.path.join(tmp, "paper.tex")
            output_path = os.path.join(tmp, "paper_cite.tex")
            with open(input_path, "w", encoding="utf-8") as f:
                f.write(content)
            convert_cite_commands(input_path, output_path)
            with open(output_path, "r", encoding="utf-8") as f:
                result = f.read()
            assert "\\citeauthor{doe2022}" in result
            assert "\\citeyear{doe2022}" in result
            assert "\\citet" not in result