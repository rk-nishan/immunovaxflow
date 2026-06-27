from pathlib import Path
from typing import List, Tuple
from Bio import SeqIO

SUPPORTED_EXTENSIONS = {".fa", ".faa", ".fasta", ".fna"}

def validate_input_path(input_path: Path) -> Path:
    """Validate that the input file exists and has a supported FASTA extension.
    
    Args:
        input_path: Path to the input file.
        
    Returns:
        The validated Path object.
        
    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the path is not a file or has an unsupported extension.
    """
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    if not input_path.is_file():
        raise ValueError(f"Input path is not a file: {input_path}")
    
    suffix = input_path.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file extension '{suffix}'. "
            f"Must be one of: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )
    return input_path

def read_fasta(input_path: Path) -> List[Tuple[str, str]]:
    """Read a FASTA file using Bio.SeqIO and return (header, sequence) pairs.
    
    Args:
        input_path: Path to the input file.
        
    Returns:
        List of tuples containing (header, sequence).
    """
    records = []
    with open(input_path, "r", encoding="utf-8") as handle:
        for record in SeqIO.parse(handle, "fasta"):
            records.append((record.description, str(record.seq)))
    return records

def write_fasta_wrapped(records: List[Tuple[str, str]], output_path: Path, width: int = 60) -> None:
    """Write FASTA records with line-wrapped sequences.
    
    Args:
        records: List of tuples containing (header, sequence).
        output_path: Path to write the FASTA file.
        width: Line width for wrapping. Defaults to 60.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as handle:
        for header, sequence in records:
            handle.write(f">{header}\n")
            for i in range(0, len(sequence), width):
                handle.write(f"{sequence[i:i+width]}\n")
