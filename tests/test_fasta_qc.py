from pathlib import Path

import pandas as pd
from typer.testing import CliRunner

from immunovaxflow.cli import app
from immunovaxflow.fasta_qc import run_fasta_qc
from immunovaxflow.logging_utils import setup_logging


def run_qc(tmp_path: Path, fasta_text: str) -> tuple[Path, Path]:
    input_file = tmp_path / "input.fasta"
    out_dir = tmp_path / "results"
    input_file.write_text(fasta_text, encoding="utf-8")

    logger = setup_logging(out_dir)
    run_fasta_qc(input_file, out_dir, logger)

    return input_file, out_dir


def test_valid_fasta_cleaning_preserves_headers_and_outputs_files(tmp_path: Path) -> None:
    _, out_dir = run_qc(
        tmp_path,
        (
            ">seq1 Valid protein sequence\n"
            "ACDEFGHIKLMNPQRSTVWY\n"
            ">seq2 Another valid protein sequence\n"
            "MVAAAWGPLLLLLLLL\n"
        ),
    )

    cleaned_fasta = (out_dir / "cleaned_sequences.fasta").read_text(encoding="utf-8")

    assert ">seq1 Valid protein sequence" in cleaned_fasta
    assert ">seq2 Another valid protein sequence" in cleaned_fasta
    assert "ACDEFGHIKLMNPQRSTVWY" in cleaned_fasta
    assert "MVAAAWGPLLLLLLLL" in cleaned_fasta
    assert (out_dir / "removed_sequences.csv").exists()
    assert (out_dir / "duplicate_sequences.csv").exists()
    assert (out_dir / "fasta_summary.csv").exists()
    assert (out_dir / "fasta_qc_log.txt").exists()


def test_lowercase_sequences_are_converted_to_uppercase(tmp_path: Path) -> None:
    _, out_dir = run_qc(
        tmp_path,
        ">lowercase\nacdefghiklmnpqrstvwy\n",
    )

    cleaned_fasta = (out_dir / "cleaned_sequences.fasta").read_text(encoding="utf-8")

    assert "ACDEFGHIKLMNPQRSTVWY" in cleaned_fasta
    assert "acdefghiklmnpqrstvwy" not in cleaned_fasta


def test_sequence_whitespace_is_removed(tmp_path: Path) -> None:
    _, out_dir = run_qc(
        tmp_path,
        ">with_whitespace\nACDE FGHI\tKLMN\nPQRS TVWY\n",
    )

    cleaned_fasta = (out_dir / "cleaned_sequences.fasta").read_text(encoding="utf-8")

    assert "ACDEFGHIKLMNPQRSTVWY" in cleaned_fasta
    assert "ACDE FGHI" not in cleaned_fasta


def test_invalid_amino_acid_sequences_are_removed(tmp_path: Path) -> None:
    _, out_dir = run_qc(
        tmp_path,
        (
            ">valid\n"
            "ACDEFGHIKLMNPQRSTVWY\n"
            ">invalid\n"
            "ACDEFGHIKLMNPQRSTVWYZ*\n"
        ),
    )

    removed_df = pd.read_csv(out_dir / "removed_sequences.csv")
    cleaned_fasta = (out_dir / "cleaned_sequences.fasta").read_text(encoding="utf-8")

    assert ">valid" in cleaned_fasta
    assert ">invalid" not in cleaned_fasta
    assert len(removed_df) == 1
    assert removed_df.loc[0, "original_header"] == "invalid"
    assert "*" in removed_df.loc[0, "invalid_characters"]
    assert "Z" in removed_df.loc[0, "invalid_characters"]


def test_duplicate_sequences_are_reported_and_excluded(tmp_path: Path) -> None:
    _, out_dir = run_qc(
        tmp_path,
        (
            ">original\n"
            "ACDEFGHIKLMNPQRSTVWY\n"
            ">duplicate\n"
            "acdefghiklmnpqrstvwy\n"
            ">unique\n"
            "MVAAAWGPLLLLLLLL\n"
        ),
    )

    duplicate_df = pd.read_csv(out_dir / "duplicate_sequences.csv")
    cleaned_fasta = (out_dir / "cleaned_sequences.fasta").read_text(encoding="utf-8")

    assert ">original" in cleaned_fasta
    assert ">unique" in cleaned_fasta
    assert ">duplicate" not in cleaned_fasta
    assert len(duplicate_df) == 1
    assert duplicate_df.loc[0, "duplicate_header"] == "duplicate"
    assert duplicate_df.loc[0, "original_matching_header"] == "original"


def test_summary_file_generation(tmp_path: Path) -> None:
    input_file, out_dir = run_qc(
        tmp_path,
        (
            ">valid_short\n"
            "MVAAAWGPLLLLLLLL\n"
            ">valid_long\n"
            "ACDEFGHIKLMNPQRSTVWY\n"
            ">invalid\n"
            "ACDEFGHIKLMNPQRSTVWYZ\n"
            ">duplicate\n"
            "MVAAAWGPLLLLLLLL\n"
        ),
    )

    summary_df = pd.read_csv(out_dir / "fasta_summary.csv")
    row = summary_df.iloc[0]

    assert len(summary_df) == 1
    assert row["input_file"] == input_file.name
    assert row["total_sequences"] == 4
    assert row["retained_sequences"] == 2
    assert row["removed_invalid_sequences"] == 1
    assert row["duplicate_sequences"] == 1
    assert row["minimum_length"] == 16
    assert row["maximum_length"] == 20
    assert row["mean_length"] == 18.0


def test_cli_command_execution(tmp_path: Path) -> None:
    runner = CliRunner()
    input_file = tmp_path / "cli_input.fasta"
    out_dir = tmp_path / "cli_results"
    input_file.write_text(
        (
            ">seq1\n"
            "ACDEFGHIKLMNPQRSTVWY\n"
            ">seq2\n"
            "ACDEFGHIKLMNPQRSTVWYZ\n"
        ),
        encoding="utf-8",
    )

    result = runner.invoke(app, ["fasta-qc", str(input_file), "--out", str(out_dir)])

    assert result.exit_code == 0
    assert "FASTA QC completed successfully" in result.stdout
    assert (out_dir / "cleaned_sequences.fasta").exists()
    assert (out_dir / "removed_sequences.csv").exists()
    assert (out_dir / "duplicate_sequences.csv").exists()
    assert (out_dir / "fasta_summary.csv").exists()
    assert (out_dir / "fasta_qc_log.txt").exists()
