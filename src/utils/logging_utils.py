"""
Logging utilities for Digital Life Wrapped
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Optional


class TeeLogger:
    """
    A logger that writes to both console and file simultaneously.
    Works like Unix 'tee' command.
    """

    def __init__(self, log_file_path: Path):
        self.terminal = sys.stdout
        self.log_file = open(log_file_path, "w", encoding="utf-8")
        self.log_file_path = log_file_path

    def write(self, message):
        self.terminal.write(message)
        self.log_file.write(message)
        self.log_file.flush()  # Ensure immediate write

    def flush(self):
        self.terminal.flush()
        self.log_file.flush()

    def close(self):
        self.log_file.close()


class LoggingContext:
    """Context manager for logging console output"""

    def __init__(self, output_dir: Path, log_filename: str = "analysis.log"):
        self.output_dir = Path(output_dir)
        self.log_filename = log_filename
        self.tee_stdout = None
        self.tee_stderr = None
        self.original_stdout = sys.stdout
        self.original_stderr = sys.stderr

    def __enter__(self):
        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Create log file path
        log_path = self.output_dir / self.log_filename

        # Write header
        with open(log_path, "w") as f:
            f.write("=== Digital Life Wrapped Analysis Log ===\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write(f"Command: {' '.join(sys.argv)}\n")
            f.write(f"Output Directory: {self.output_dir}\n")
            f.write(f"{'='*50}\n\n")

        # Set up tee loggers
        self.tee_stdout = TeeLogger(log_path)
        self.tee_stderr = self.tee_stdout  # Use same file for both

        # Redirect stdout and stderr
        sys.stdout = self.tee_stdout
        sys.stderr = self.tee_stderr

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # Restore original stdout and stderr
        sys.stdout = self.original_stdout
        sys.stderr = self.original_stderr

        # Close the log file
        if self.tee_stdout:
            # Write footer
            self.tee_stdout.write(f"\n{'='*50}\n")
            self.tee_stdout.write(
                f"Analysis completed at: {datetime.now().isoformat()}\n"
            )
            if exc_type:
                self.tee_stdout.write(
                    f"Exit with error: {exc_type.__name__}: {exc_val}\n"
                )
            else:
                self.tee_stdout.write("Exit code: 0 (success)\n")
            self.tee_stdout.close()

        # Don't suppress exceptions
        return False


def setup_logging(output_dir: Optional[Path] = None) -> Optional[LoggingContext]:
    """
    Set up logging for analysis run.
    Returns a LoggingContext if output_dir is provided, otherwise None.
    """
    if output_dir:
        return LoggingContext(output_dir)
    return None
