import logging
from pathlib import Path

def setup_logging(output_dir: Path) -> logging.Logger:
    """Set up logging to console and a log file in the output directory.
    
    Args:
        output_dir: Path to the directory where the log file will be created.
        
    Returns:
        A configured logging.Logger instance.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    log_file = output_dir / "fasta_qc_log.txt"
    
    logger = logging.getLogger("immunovaxflow")
    logger.setLevel(logging.INFO)
    
    # Remove existing handlers to avoid duplicates
    if logger.handlers:
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            
    formatter = logging.Formatter("[%(asctime)s] %(levelname)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler
    file_handler = logging.FileHandler(log_file, mode="w", encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger
