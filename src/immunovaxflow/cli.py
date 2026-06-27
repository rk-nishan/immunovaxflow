from pathlib import Path

import typer

from immunovaxflow.fasta_qc import run_fasta_qc
from immunovaxflow.io_utils import validate_input_path
from immunovaxflow.logging_utils import setup_logging

app = typer.Typer(
    help="ImmunoVaxFlow: Clean reproducible immunoinformatics workflows.",
    no_args_is_help=True,
)


@app.callback()
def main() -> None:
    """ImmunoVaxFlow command-line interface."""


@app.command("fasta-qc")
def fasta_qc(
    input_fasta: Path = typer.Argument(..., help="Path to the input protein FASTA file."),
    out: Path = typer.Option(Path("results"), "--out", "-o", help="Directory where results will be written."),
) -> None:
    """Run quality control, cleaning, and reporting on protein FASTA sequences."""
    try:
        logger = setup_logging(out)
    except Exception as e:
        typer.echo(f"Error initializing logging: {e}", err=True)
        raise typer.Exit(code=1)

    try:
        validated_input = validate_input_path(input_fasta)
    except Exception as e:
        logger.error(f"Input validation error: {e}")
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(code=1)

    try:
        run_fasta_qc(validated_input, out, logger)
        logger.info("FASTA QC completed successfully.")
        typer.echo(f"FASTA QC completed successfully. Results saved in: {out}")
    except Exception as e:
        logger.error(f"Execution error: {e}")
        typer.echo(f"Error during execution: {e}", err=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
