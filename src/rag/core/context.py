"""Pipeline context for shared state between steps."""

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class PipelineContext:
    """Shared state passed through pipeline steps."""

    # Input
    folder_id: str = ""
    sample_text: str = ""
    source_type: str = "google_drive"  # "google_drive" | "sample"

    # Intermediate data
    raw_files: List[Dict] = field(default_factory=list)
    parsed_docs: List[Dict] = field(default_factory=list)
    chunked_docs: List[Dict] = field(default_factory=list)
    all_chunks: List[Dict] = field(default_factory=list)

    # Output
    indexed_count: int = 0
    error_count: int = 0

    # Metadata
    errors: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_error(self, error: str) -> None:
        """Add an error message to the context."""
        self.errors.append(error)

    def to_response(self) -> Dict:
        """Convert context to API response format."""
        return {
            "status": "success" if not self.errors else "partial_success",
            "documents_processed": len(self.chunked_docs),
            "chunks_indexed": self.indexed_count,
            "errors": self.error_count,
            "error_messages": self.errors,
            "source": self.source_type,
        }
