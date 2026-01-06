"""
Export Module

Handles exporting flashcards to various formats (JSON, CSV, Anki, plain text).
"""

import json
import csv
from typing import List, Dict, Any
from pathlib import Path
from src.flashcard_generator import Flashcard


class BaseExporter:
    """Base class for exporters."""

    def __init__(self, output_path: str):
        """
        Initialize exporter.

        Args:
            output_path: Path to output file
        """
        self.output_path = Path(output_path)

    def export(self, flashcards: List[Flashcard]) -> None:
        """
        Export flashcards to file.

        Args:
            flashcards: List of flashcards to export
        """
        raise NotImplementedError


class JSONExporter(BaseExporter):
    """Export flashcards to JSON format."""

    def export(self, flashcards: List[Flashcard]) -> None:
        """Export to JSON."""
        data = [card.to_dict() for card in flashcards]

        self.output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


class CSVExporter(BaseExporter):
    """Export flashcards to CSV format."""

    def export(self, flashcards: List[Flashcard]) -> None:
        """Export to CSV."""
        if not flashcards:
            return

        self.output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.output_path, 'w', encoding='utf-8', newline='') as f:
            fieldnames = ['front', 'back', 'type', 'topic', 'source', 'priority', 'created_date']
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            writer.writeheader()
            for card in flashcards:
                card_dict = card.to_dict()
                # Remove metadata for CSV simplicity
                card_dict.pop('metadata', None)
                writer.writerow(card_dict)


class AnkiExporter(BaseExporter):
    """
    Export flashcards to Anki-compatible text format.

    Note: This creates a text file that can be imported into Anki.
    For .apkg format, you would need the anki package which is more complex.
    """

    def export(self, flashcards: List[Flashcard]) -> None:
        """
        Export to Anki text format.

        Format: front TAB back TAB tags
        """
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.output_path, 'w', encoding='utf-8') as f:
            for card in flashcards:
                # Create tags from topic and type
                tags = f"{card.topic.replace(' ', '_')} {card.card_type}"

                # Clean text for Anki (remove newlines, use HTML breaks if needed)
                front = card.front.replace('\n', '<br>')
                back = card.back.replace('\n', '<br>')

                # Write in Anki format: front TAB back TAB tags
                f.write(f"{front}\t{back}\t{tags}\n")


class PlainTextExporter(BaseExporter):
    """Export flashcards to human-readable plain text format."""

    def export(self, flashcards: List[Flashcard]) -> None:
        """Export to plain text."""
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.output_path, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("FLASHCARDS\n")
            f.write("=" * 80 + "\n\n")

            for i, card in enumerate(flashcards, 1):
                f.write(f"Card #{i}\n")
                f.write("-" * 80 + "\n")
                f.write(f"Topic: {card.topic}\n")
                f.write(f"Type: {card.card_type}\n")
                f.write(f"Priority: {card.priority}\n")
                f.write(f"\nQ: {card.front}\n")
                f.write(f"\nA: {card.back}\n")
                f.write("\n" + "=" * 80 + "\n\n")


class ExporterFactory:
    """Factory for creating exporters based on format."""

    EXPORTERS = {
        'json': JSONExporter,
        'csv': CSVExporter,
        'anki': AnkiExporter,
        'txt': PlainTextExporter,
        'text': PlainTextExporter
    }

    @classmethod
    def create_exporter(cls, format_type: str, output_path: str) -> BaseExporter:
        """
        Create an exporter for the specified format.

        Args:
            format_type: Format type (json, csv, anki, txt)
            output_path: Output file path

        Returns:
            Exporter instance

        Raises:
            ValueError: If format is not supported
        """
        format_lower = format_type.lower()

        if format_lower not in cls.EXPORTERS:
            raise ValueError(
                f"Unsupported format: {format_type}. "
                f"Supported formats: {', '.join(cls.EXPORTERS.keys())}"
            )

        exporter_class = cls.EXPORTERS[format_lower]
        return exporter_class(output_path)

    @classmethod
    def get_supported_formats(cls) -> List[str]:
        """Get list of supported export formats."""
        return list(cls.EXPORTERS.keys())


def export_flashcards(
    flashcards: List[Flashcard],
    output_path: str,
    format_type: str = 'json'
) -> None:
    """
    Convenience function to export flashcards.

    Args:
        flashcards: List of flashcards to export
        output_path: Output file path
        format_type: Format type (json, csv, anki, txt)
    """
    exporter = ExporterFactory.create_exporter(format_type, output_path)
    exporter.export(flashcards)
