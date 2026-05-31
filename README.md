# latex-tools

A collection of Python tools for processing LaTeX documents and bibliographies.

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## Features

| Tool | Description |
|---|---|
| **bib_formatter** | Clean and format BibTeX files: remove unwanted fields, convert accented characters to LaTeX commands, capitalize proper nouns, sanitize DOIs, and remove duplicates |
| **sort_bib** | Sort BibTeX entries alphabetically by author and year |
| **split_bib** | Split BibTeX files by citation status (cited vs. non-cited) or by size |
| **bib_to_bibitem** | Convert `.bib` entries to LaTeX `\bibitem` format for use in `thebibliography` environments |
| **convert_cite_commands** | Convert `\citep`/`\citet` commands to basic `\cite`, `\citeauthor`, and `\citeyear` |
| **indent_fixer** | Fix indentation in LaTeX documents based on section depth and environment nesting |

## Installation

```bash
pip install latex-tools
```

Or install from source:

```bash
git clone https://github.com/juanmalagon/latex-tools.git
cd latex-tools
pip install -e .
```

For proper noun capitalization in titles, install the optional spaCy dependency:

```bash
pip install "latex-tools[spacy]"
python -m spacy download en_core_web_sm
```

## Usage

### CLI Commands

Each tool provides a command-line interface. After installation, the following commands are available:

#### Format and clean a BibTeX file

```bash
latex-format-bib input.bib output.bib
```

Cleans a bibliography by:
- Lowercasing citation keys
- Removing `abstract`, `file`, `keywords`, and `url` fields
- Formatting journal names in curly braces
- Capitalizing proper nouns in titles
- Converting accented characters to LaTeX commands
- Sanitizing DOIs (removing URL prefixes)
- Removing duplicate entries

#### Sort a BibTeX file

```bash
latex-sort-bib input.bib sorted.bib
```

Sorts entries alphabetically by author, then by year (most recent first).

#### Split a BibTeX file

By citation status:

```bash
latex-split-bib by-citation main.tex references.bib --output-prefix references
```

Produces `references_cited.bib` and `references_non_cited.bib`.

By size:

```bash
latex-split-bib by-size references.bib --max-entries 20
```

Splits a large `.bib` file into smaller files (e.g., `references_01.bib`, `references_02.bib`, …).

#### Convert `.bib` to `\bibitem` format

```bash
latex-bib-to-bibitem references.bib bibliography.tex
```

Generates a `thebibliography` environment suitable for inclusion in LaTeX documents.

#### Convert citation commands

```bash
latex-convert-cite paper.tex -o paper_plain.tex
```

Converts `\citep{…}` → `\cite{…}` and `\citet{…}` → `\citeauthor{…} (\citeyear{…})`.

#### Fix LaTeX indentation

```bash
latex-fix-indent manuscript.tex -o manuscript_fixed.tex
```

Standardizes indentation: preamble at 0, sections/subsections/subsubsections at increasing depth, and environment nesting adds extra tabs. If `-o` is omitted, the output is written to `<input>_fixed.tex`.

### Python API

Each module can also be used programmatically:

```python
from latex_tools.bib_formatter import process_bib_file
process_bib_file("input.bib", "output.bib")

from latex_tools.sort_bib import sort_bib_file
sort_bib_file("references.bib", "sorted.bib")

from latex_tools.split_bib import extract_citations, split_by_citation
keys = extract_citations("main.tex")
split_by_citation("references.bib", keys)

from latex_tools.bib_to_bibitem import bib_to_bibitem
bib_to_bibitem("references.bib", "bibliography.tex")

from latex_tools.convert_cite_commands import convert_cite_commands
convert_cite_commands("paper.tex", "paper_plain.tex")

from latex_tools.indent_fixer import fix_indentation
fix_indentation("manuscript.tex", "manuscript_fixed.tex")
```

## Development

### Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Testing

```bash
pytest tests/
```

### Code Quality

```bash
black src/ tests/
ruff check src/ tests/
mypy src/
```

### Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## Project Structure

```
latex-tools/
├── src/
│   └── latex_tools/
│       ├── __init__.py                # Package metadata
│       ├── bib_formatter.py           # Clean & format BibTeX files
│       ├── sort_bib.py                # Sort BibTeX entries
│       ├── split_bib.py               # Split BibTeX by citation/size
│       ├── bib_to_bibitem.py          # Convert .bib → \bibitem
│       ├── convert_cite_commands.py   # Convert natbib → plain \cite
│       └── indent_fixer.py            # Fix LaTeX document indentation
├── tests/
│   ├── __init__.py
│   └── test_tools.py                  # Unit tests for all modules
├── README.md
├── CONTRIBUTING.md
├── Makefile
├── pyproject.toml
├── LICENSE
└── .gitignore
```

## License

Apache License 2.0. See [LICENSE](LICENSE) for details.