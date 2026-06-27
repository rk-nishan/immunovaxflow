import logging
from pathlib import Path
from typing import List, Tuple, Dict, Any
import pandas as pd
from immunovaxflow.io_utils import read_fasta, write_fasta_wrapped

# 20 standard amino acids
STANDARD_AA = set("ACDEFGHIKLMNPQRSTVWY")

def run_fasta_qc(input_path: Path, output_dir: Path, logger: logging.Logger) -> Dict[str, Any]:
    """Run Quality Control and cleaning on a protein FASTA file.
    
    Args:
        input_path: Path to the input FASTA file.
        output_dir: Path to the output directory.
        logger: Logger instance for logging messages.
        
    Returns:
        A dictionary containing summary statistics of the run.
    """
    logger.info(f"Starting FASTA QC on: {input_path}")
    
    try:
        raw_records = read_fasta(input_path)
    except Exception as e:
        logger.error(f"Failed to read FASTA file: {e}")
        raise
        
    logger.info(f"Loaded {len(raw_records)} sequences from input file.")
    
    retained_records: List[Tuple[str, str]] = []
    removed_records: List[Dict[str, Any]] = []
    duplicate_records: List[Dict[str, Any]] = []
    
    # Dictionary mapping valid cleaned_sequence -> first seen original_header
    seen_valid_sequences: Dict[str, str] = {}
    
    for header, seq in raw_records:
        # Convert sequence to uppercase and remove all whitespace
        cleaned_seq = seq.upper()
        cleaned_seq = "".join(cleaned_seq.split())
        seq_len = len(cleaned_seq)
        
        # Check for empty sequences
        if seq_len == 0:
            removed_records.append({
                "original_header": header,
                "cleaned_sequence": cleaned_seq,
                "sequence_length": seq_len,
                "invalid_characters": "",
                "removal_reason": "Empty sequence"
            })
            continue
            
        # Detect invalid characters
        invalid_chars = sorted(list(set(cleaned_seq) - STANDARD_AA))
        if invalid_chars:
            invalid_chars_str = ", ".join(invalid_chars)
            removed_records.append({
                "original_header": header,
                "cleaned_sequence": cleaned_seq,
                "sequence_length": seq_len,
                "invalid_characters": invalid_chars_str,
                "removal_reason": f"Contains invalid characters: {invalid_chars_str}"
            })
            continue
            
        # Duplicate detection (only for valid sequences)
        if cleaned_seq in seen_valid_sequences:
            duplicate_records.append({
                "duplicate_header": header,
                "original_matching_header": seen_valid_sequences[cleaned_seq],
                "sequence_length": seq_len,
                "removal_reason": "Duplicate sequence"
            })
        else:
            seen_valid_sequences[cleaned_seq] = header
            retained_records.append((header, cleaned_seq))
            
    # Calculate statistics on retained sequences
    total_seqs = len(raw_records)
    retained_count = len(retained_records)
    removed_count = len(removed_records)
    duplicate_count = len(duplicate_records)
    
    lengths = [len(seq) for _, seq in retained_records]
    if lengths:
        min_len = min(lengths)
        max_len = max(lengths)
        mean_len = sum(lengths) / len(lengths)
    else:
        min_len = 0
        max_len = 0
        mean_len = 0.0
        
    logger.info(
        f"Processing complete: {retained_count} retained, "
        f"{removed_count} invalid removed, {duplicate_count} duplicates removed."
    )
    
    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. write cleaned_sequences.fasta (60-char line wrapping)
    cleaned_fasta_path = output_dir / "cleaned_sequences.fasta"
    write_fasta_wrapped(retained_records, cleaned_fasta_path)
    logger.info(f"Wrote cleaned sequences to: {cleaned_fasta_path}")
    
    # 2. write removed_sequences.csv
    removed_df = pd.DataFrame(removed_records, columns=[
        "original_header", "cleaned_sequence", "sequence_length", "invalid_characters", "removal_reason"
    ])
    removed_csv_path = output_dir / "removed_sequences.csv"
    removed_df.to_csv(removed_csv_path, index=False)
    logger.info(f"Wrote removed sequences report to: {removed_csv_path}")
    
    # 3. write duplicate_sequences.csv
    duplicate_df = pd.DataFrame(duplicate_records, columns=[
        "duplicate_header", "original_matching_header", "sequence_length", "removal_reason"
    ])
    duplicate_csv_path = output_dir / "duplicate_sequences.csv"
    duplicate_df.to_csv(duplicate_csv_path, index=False)
    logger.info(f"Wrote duplicate sequences report to: {duplicate_csv_path}")
    
    # 4. write fasta_summary.csv
    summary_data = {
        "input_file": [input_path.name],
        "total_sequences": [total_seqs],
        "retained_sequences": [retained_count],
        "removed_invalid_sequences": [removed_count],
        "duplicate_sequences": [duplicate_count],
        "minimum_length": [min_len],
        "maximum_length": [max_len],
        "mean_length": [mean_len]
    }
    summary_df = pd.DataFrame(summary_data)
    summary_csv_path = output_dir / "fasta_summary.csv"
    summary_df.to_csv(summary_csv_path, index=False)
    logger.info(f"Wrote summary report to: {summary_csv_path}")
    
    return {
        "input_file": input_path.name,
        "total_sequences": total_seqs,
        "retained_sequences": retained_count,
        "removed_invalid_sequences": removed_count,
        "duplicate_sequences": duplicate_count,
        "minimum_length": min_len,
        "maximum_length": max_len,
        "mean_length": mean_len
    }
