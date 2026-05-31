# Contributing

Thank you for your interest in contributing to `latex-tools`! We welcome contributions of all kinds: bug reports, feature requests, documentation improvements, and code changes.

## Development Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/juanmalagon/latex-tools.git
   cd latex-tools
   ```

2. **Create a virtual environment**

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install in development mode with dev dependencies**

   ```bash
   pip install -e ".[dev]"
   ```

## Code Quality

We use the following tools to maintain code quality:

- **[Black](https://github.com/psf/black)** – deterministic code formatting
- **[Ruff](https://github.com/astral-sh/ruff)** – fast Python linter
- **[Mypy](https://mypy-lang.org/)** – static type checking

Run all checks before submitting a PR:

```bash
make check
```

Or run them individually:

```bash
black src/ tests/
ruff check src/ tests/
mypy src/
```

## Testing

Tests are written with `pytest` and located in the `tests/` directory.

```bash
make test
```

To run with coverage:

```bash
make coverage
```

## Pre-commit Hooks (Recommended)

Install pre-commit hooks to automatically run checks:

```bash
pip install pre-commit
pre-commit install
```

## Pull Request Process

1. Fork the repository and create a feature branch from `main`.
2. Make your changes, following the existing code style.
3. Add or update tests as needed.
4. Run `make check` and `make test` to verify everything passes.
5. Submit a pull request with a clear description of the changes.

## Reporting Issues

Please include:

- A clear, descriptive title.
- Steps to reproduce the issue.
- Expected vs. actual behavior.
- Python version and operating system.