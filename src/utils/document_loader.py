"""Document loader — Ingest documents from various sources for compliance analysis."""

import json
from pathlib import Path
from typing import AsyncGenerator


class DocumentLoader:
    """Load documents from files, directories, or streams for analysis."""

    SUPPORTED_FORMATS = {".txt", ".md", ".pdf", ".json", ".html", ".docx"}

    def __init__(self, source_path: str = None):
        self.source_path = Path(source_path) if source_path else None

    async def load_file(self, path: str) -> str:
        """Load a single document file."""
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"Document not found: {path}")

        if p.suffix == ".json":
            with open(p) as f:
                data = json.load(f)
                return json.dumps(data, indent=2)
        elif p.suffix in {".txt", ".md"}:
            return p.read_text(encoding="utf-8")
        else:
            return p.read_text(encoding="utf-8", errors="ignore")

    async def load_directory(self, path: str) -> AsyncGenerator[dict, None]:
        """Load all supported documents from a directory."""
        p = Path(path)
        for file in sorted(p.rglob("*")):
            if file.suffix in self.SUPPORTED_FORMATS and file.is_file():
                content = await self.load_file(str(file))
                yield {
                    "filename": file.name,
                    "path": str(file),
                    "content": content,
                    "context": {"source": "directory", "format": file.suffix},
                }

    async def load_text(self, text: str, metadata: dict = None) -> dict:
        """Create a document dict from raw text."""
        return {
            "content": text,
            "context": metadata or {"source": "direct_input"},
        }
