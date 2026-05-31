"""Tests for latex-tools modules."""

import os
import tempfile

from latex_tools.bib_formatter import convert_accents, sanitize_doi, format_journal_name
from latex_tools.sort_bib import sort_bib_file
from latex_tools.bib_to_bibitem import bib_to_bibitem
from latex_tools.convert_cite_commands import convert_cite_commands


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