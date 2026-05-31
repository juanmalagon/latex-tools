"""Format and clean BibTeX files.

This module provides tools for cleaning and formatting BibTeX bibliographic
entries. It can remove unwanted fields, format journal names, convert accented
characters to LaTeX commands, capitalize proper nouns in titles (using spaCy
for multi-language support), and remove duplicate entries.
"""

import argparse
from typing import Any, Dict, Optional

import bibtexparser


def convert_accents(text: str) -> str:
    """Convert accented characters to LaTeX format.

    Args:
        text: Input string possibly containing accented characters.

    Returns:
        String with accented characters replaced by LaTeX command sequences.
    """
    replacements: Dict[str, str] = {
        "é": "\\'{e}",
        "è": "\\`{e}",
        "ê": "\\^{e}",
        "ë": '\\"{e}',
        "á": "\\'{a}",
        "à": "\\`{a}",
        "â": "\\^{a}",
        "ä": '\\"{a}',
        "í": "\\'{i}",
        "ì": "\\`{i}",
        "î": "\\^{i}",
        "ï": '\\"{i}',
        "ó": "\\'{o}",
        "ò": "\\`{o}",
        "ô": "\\^{o}",
        "ö": '\\"{o}',
        "ú": "\\'{u}",
        "ù": "\\`{u}",
        "û": "\\^{u}",
        "ü": '\\"{u}',
        "ñ": "\\~{n}",
        "ç": "\\c{c}",
    }
    for char, latex in replacements.items():
        text = text.replace(char, latex)
    return text


def format_journal_name(journal: str) -> str:
    """Ensure journal names are enclosed in curly braces to preserve capitalization.

    Args:
        journal: Journal name string.

    Returns:
        Journal name wrapped in curly braces, or empty string if input is empty.
    """
    return f"{{{journal}}}" if journal else journal


def capitalize_proper_nouns(
    title: str, lang: str = "en"
) -> str:
    """Capitalize proper nouns in a title using spaCy NLP.

    Requires spaCy language models to be installed (en_core_web_sm,
    es_core_news_sm, pt_core_news_sm).

    Args:
        title: Title string to process.
        lang: Language code ('en', 'es', 'pt'). Defaults to 'en'.

    Returns:
        Title with proper nouns wrapped in curly braces.
    """
    try:
        if lang == "en":
            import spacy

            nlp = spacy.load("en_core_web_sm")
        elif lang == "es":
            import spacy

            nlp = spacy.load("es_core_news_sm")
        elif lang == "pt":
            import spacy

            nlp = spacy.load("pt_core_news_sm")
        else:
            return title

        doc = nlp(title)
        new_title = []
        for token in doc:
            if token.ent_type_ in ("PERSON", "GPE", "ORG"):
                new_title.append(f"{{{token.text}}}")
            else:
                new_title.append(token.text)
        return " ".join(new_title)
    except ImportError:
        return title
    except OSError:
        return title


def sanitize_doi(text: str) -> str:
    """Sanitize a DOI by removing URL prefixes."""
    doi = text.strip()
    for prefix in ["https://doi.org/", "http://doi.org/", "doi:"]:
        if doi.startswith(prefix):
            doi = doi[len(prefix) :]
    return doi


def clean_bib_file(bib_data: Any) -> Any:
    """Process a BibTeX database for formatting and cleanup.

    Performs the following operations:
    - Lowercases all citation keys
    - Removes unwanted fields (abstract, file, keywords, url)
    - Formats journal names to preserve capitalization
    - Capitalizes proper nouns in titles (multi-language with spaCy)
    - Converts accented characters to LaTeX commands
    - Sanitizes DOIs (removes URL prefixes)
    - Removes duplicate entries based on DOI, title, or author

    Args:
        bib_data: A bibtexparser BibDatabase object.

    Returns:
        The cleaned BibDatabase object.
    """
    seen_entries: set = set()
    cleaned_entries = []

    for entry in bib_data.entries:
        citation_key = entry.get("ID", "").lower()
        entry["ID"] = citation_key

        # Remove unwanted fields
        for field in ("abstract", "file", "keywords", "url"):
            entry.pop(field, None)

        # Sanitize DOI
        if "doi" in entry:
            entry["doi"] = sanitize_doi(entry["doi"])

        # Format journal name
        if "journal" in entry:
            entry["journal"] = format_journal_name(entry["journal"])

        # Handle title formatting and proper noun capitalization
        if "title" in entry:
            lang = entry.get("language", "en")
            entry["title"] = capitalize_proper_nouns(entry["title"], lang)
            entry["title"] = convert_accents(entry["title"])

        # Convert author names to LaTeX-friendly format
        if "author" in entry:
            entry["author"] = convert_accents(entry["author"])

        # Check for duplicates based on DOI, title, or author list
        unique_key = (
            entry.get("doi", "") or entry.get("title", "") or entry.get("author", "")
        )
        if unique_key in seen_entries:
            continue
        seen_entries.add(unique_key)
        cleaned_entries.append(entry)

    bib_data.entries = cleaned_entries
    return bib_data


def process_bib_file(input_file: str, output_file: str) -> None:
    """Read, clean, and write a BibTeX file.

    Args:
        input_file: Path to the input .bib file.
        output_file: Path where the cleaned .bib file will be saved.
    """
    with open(input_file, "r", encoding="utf-8") as bibfile:
        bib_data = bibtexparser.load(bibfile)

    cleaned_bib_data = clean_bib_file(bib_data)

    with open(output_file, "w", encoding="utf-8") as bibfile:
        bibtexparser.dump(cleaned_bib_data, bibfile)

    print(f"Processed bibliography saved to {output_file}")


def main() -> None:
    """Command-line entry point for formatting BibTeX files."""
    parser = argparse.ArgumentParser(
        description="Format and clean a BibTeX file. "
        "Removes unwanted fields, formats journal names, "
        "converts accented characters to LaTeX, "
        "capitalizes proper nouns, and removes duplicates."
    )
    parser.add_argument("input", help="Input .bib file")
    parser.add_argument("output", help="Output .bib file")
    args = parser.parse_args()
    process_bib_file(args.input, args.output)


if __name__ == "__main__":
    main()