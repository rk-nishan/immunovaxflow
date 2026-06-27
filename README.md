# ImmunoVaxFlow

A clean open-source Python toolkit for reproducible immunoinformatics workflows.

## Version 0.1 Scope

Version 0.1 focuses strictly on FASTA quality control, cleaning, and reporting. Advanced workflows such as epitope analysis, vaccine design, structure validation, docking, and web automation are intentionally excluded. See [docs/v0.1_scope.md](docs/v0.1_scope.md) for more information.

## Installation

Clone the repository, then install ImmunoVaxFlow locally in development mode:

```bash
pip install -e .
```

To install the optional development dependencies (such as `pytest`):

```bash
pip install -e .[dev]
```

## CLI Usage

ImmunoVaxFlow provides a command-line interface named `immunovaxflow`.

### FASTA Quality Control & Cleaning

Run the quality control pipeline on a protein FASTA file:

```bash
immunovaxflow fasta-qc input.fasta --out results/
```

Supported FASTA extensions: `.fa`, `.faa`, `.fasta`, and `.fna`.

### Output Files

The command writes five output files into the specified directory:

1. **`cleaned_sequences.fasta`**: Cleaned, valid protein sequences wrapped at 60 characters.
2. **`removed_sequences.csv`**: Contains invalid sequences with columns:
   - `original_header`
   - `cleaned_sequence`
   - `sequence_length`
   - `invalid_characters`
   - `removal_reason`
3. **`duplicate_sequences.csv`**: Contains duplicate sequences with columns:
   - `duplicate_header`
   - `original_matching_header`
   - `sequence_length`
   - `removal_reason`
4. **`fasta_summary.csv`**: Run statistics with columns:
   - `input_file`
   - `total_sequences`
   - `retained_sequences`
   - `removed_invalid_sequences`
   - `duplicate_sequences`
   - `minimum_length`
   - `maximum_length`
   - `mean_length`
5. **`fasta_qc_log.txt`**: Execution logs.

## Running Tests

Run the test suite using `pytest`:

```bash
python -m pytest
```

On Windows, if the `python` command points to another Python installation, use the Python launcher:

```bash
py -3 -m pytest
```

## Contributing

ImmunoVaxFlow v0.1 is intentionally small. Please keep contributions within the documented FASTA QC, cleaning, and summary reporting scope. See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/v0.1_scope.md](docs/v0.1_scope.md) before opening a pull request.
