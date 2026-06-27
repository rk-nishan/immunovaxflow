\# ImmunoVaxFlow agent instructions



\## Project goal



Build ImmunoVaxFlow as a clean open-source Python toolkit for reproducible immunoinformatics workflows.



Version 0.1 must include only:



1\. FASTA quality control

2\. FASTA cleaning

3\. FASTA summary reporting



Do not implement epitope table cleaning, epitope ranking, vaccine construct generation, docking, structure validation, population coverage, or web automation in v0.1.



\## Strict exclusions



Do not add:



\* browser automation

\* Playwright

\* Selenium

\* automated webserver submission

\* scraping

\* CAPTCHA/session handling

\* mass job submission to third-party websites

\* private user-specific file paths

\* epitope prediction

\* epitope cleaning

\* vaccine construct generation

\* docking workflows

\* structure prediction workflows



\## Technical requirements



Use Python 3.10+.

Use a modern src-layout package.

Use pathlib for paths.

Use pandas for tabular output files.

Use Biopython for FASTA parsing if useful.

Use Typer for the command-line interface.

Use pytest for tests.

Use type hints where practical.

Keep modules small and readable.

Avoid hard-coded absolute paths.

Every CLI command must create clear output files and a short log file.



\## Version 0.1 CLI command



Implement only this command:



immunovaxflow fasta-qc input.fasta --out results/



\## FASTA QC requirements



The FASTA QC command should:



\* read protein FASTA files

\* support .fa, .faa, .fasta, and .fna extensions

\* parse FASTA headers and sequences

\* convert sequences to uppercase

\* remove whitespace from sequences

\* retain only sequences containing the 20 standard amino acids: ACDEFGHIKLMNPQRSTVWY

\* remove sequences with invalid characters

\* detect duplicate sequences

\* preserve valid FASTA headers

\* write cleaned\_sequences.fasta

\* write removed\_sequences.csv

\* write duplicate\_sequences.csv

\* write fasta\_summary.csv

\* write fasta\_qc\_log.txt



\## Documentation requirements



Create:



\* README.md with project purpose and v0.1 usage examples

\* docs/v0.1\_scope.md explaining what is included and excluded

\* examples/ with tiny example FASTA files



\## Testing requirements



Add pytest tests for:



\* valid FASTA cleaning

\* lowercase to uppercase conversion

\* whitespace removal

\* invalid amino acid removal

\* duplicate sequence detection

\* correct summary file generation

\* CLI command execution



Run tests before finishing.



