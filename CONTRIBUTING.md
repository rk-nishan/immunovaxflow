# Contributing to ImmunoVaxFlow

Thank you for helping improve ImmunoVaxFlow.

## Version 0.1 Scope

Version 0.1 is limited to protein FASTA quality control, FASTA cleaning, and FASTA summary reporting.

Please do not add epitope prediction, epitope cleaning, vaccine construct generation, docking, structure prediction, population coverage, browser automation, scraping, or automated third-party webserver submission workflows.

## Development Setup

Install the project with development dependencies:

```bash
pip install -e .[dev]
```

Run the tests:

```bash
python -m pytest
```

On Windows, if needed:

```bash
py -3 -m pytest
```

## Pull Request Checklist

- Keep changes within the v0.1 FASTA QC scope.
- Add or update tests for behavior changes.
- Run the full test suite before opening a pull request.
- Avoid hard-coded absolute paths and private user-specific files.
- Keep modules small, readable, and typed where practical.
