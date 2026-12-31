"""Shared path resolution for Stage13 replay runners and supervisors."""
from pathlib import Path

def resolve_stage13_output_directory(
    repo_root: Path, run_id: str, output_directory: str | Path | None = None
) -> Path:
    """Use the supervisor-provided directory, or the canonical run directory."""
    if output_directory is not None and str(output_directory).strip():
        return Path(output_directory).expanduser().resolve()
    return (repo_root / "reports" / "validation" / run_id.replace("-", "_")).resolve()
