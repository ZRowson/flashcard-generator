#!/usr/bin/env python3
"""
Flashcard Generator - Main CLI Application

Generate flashcards from markdown notes.
"""

import argparse
import sys
from pathlib import Path
from typing import List, Dict, Any

from src.markdown_parser import MarkdownParser
from src.content_extractor import ContentExtractor
from src.flashcard_generator import FlashcardGenerator, Flashcard
from src.exporters import export_flashcards, ExporterFactory
from src.ai_extractor import AIContentExtractor, is_ai_extraction_available


class FlashcardGeneratorCLI:
    """Command-line interface for flashcard generation."""

    def __init__(self):
        """Initialize the CLI."""
        self.parser = self._create_parser()
        self.args = None

    def _create_parser(self) -> argparse.ArgumentParser:
        """Create argument parser."""
        parser = argparse.ArgumentParser(
            description='Generate flashcards from markdown notes',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  # Process a single file
  python flashcard_generator.py notes/lecture1.md -o output/flashcards.json

  # Batch process all files in a directory
  python flashcard_generator.py notes/ -o output/ --format anki

  # Interactive mode with preview
  python flashcard_generator.py notes/chapter3.md --interactive

  # Custom settings
  python flashcard_generator.py notes/ --max-cards 50 --focus-headers "Key Concepts,Definitions"
            """
        )

        # Input arguments
        parser.add_argument(
            'input',
            help='Input markdown file or directory'
        )

        parser.add_argument(
            '-o', '--output',
            required=True,
            help='Output file or directory'
        )

        # Format options
        parser.add_argument(
            '--format',
            choices=ExporterFactory.get_supported_formats(),
            default='json',
            help='Output format (default: json)'
        )

        # Filtering options
        parser.add_argument(
            '--min-cards',
            type=int,
            default=0,
            help='Minimum number of flashcards to generate per file'
        )

        parser.add_argument(
            '--max-cards',
            type=int,
            help='Maximum number of flashcards to generate per file'
        )

        parser.add_argument(
            '--focus-headers',
            help='Comma-separated list of header names to focus on'
        )

        parser.add_argument(
            '--exclude-headers',
            help='Comma-separated list of header names to exclude (default: examples)'
        )

        # AI extraction option
        parser.add_argument(
            '--ai',
            action='store_true',
            help='Use AI-powered extraction (requires ANTHROPIC_API_KEY)'
        )

        parser.add_argument(
            '--ai-model',
            default='claude-3-5-sonnet-20241022',
            help='Claude model to use for AI extraction (default: claude-3-5-sonnet-20241022)'
        )

        # Interactive options
        parser.add_argument(
            '--interactive',
            action='store_true',
            help='Interactive mode to review and approve flashcards'
        )

        parser.add_argument(
            '--preview',
            action='store_true',
            help='Preview generated flashcards without exporting'
        )

        # Verbosity
        parser.add_argument(
            '-v', '--verbose',
            action='store_true',
            help='Verbose output'
        )

        parser.add_argument(
            '--stats',
            action='store_true',
            help='Show statistics after generation'
        )

        return parser

    def run(self, args=None):
        """
        Run the CLI application.

        Args:
            args: Command line arguments (for testing)
        """
        self.args = self.parser.parse_args(args)

        # Validate input
        input_path = Path(self.args.input)
        if not input_path.exists():
            print(f"Error: Input path '{self.args.input}' does not exist")
            sys.exit(1)

        # Get list of markdown files to process
        md_files = self._get_markdown_files(input_path)

        if not md_files:
            print(f"Error: No markdown files found in '{self.args.input}'")
            sys.exit(1)

        if self.args.verbose:
            print(f"Found {len(md_files)} markdown file(s) to process")

        # Process files
        all_flashcards = []
        for md_file in md_files:
            if self.args.verbose:
                print(f"\nProcessing: {md_file}")

            flashcards = self._process_file(md_file)
            all_flashcards.extend(flashcards)

            if self.args.verbose:
                print(f"  Generated {len(flashcards)} flashcard(s)")

        # Interactive mode
        if self.args.interactive:
            all_flashcards = self._interactive_review(all_flashcards)

        # Preview mode
        if self.args.preview:
            self._preview_flashcards(all_flashcards)
            return

        # Export flashcards
        if all_flashcards:
            self._export_flashcards(all_flashcards, md_files)
            print(f"\nSuccessfully generated {len(all_flashcards)} flashcard(s)")
        else:
            print("\nNo flashcards were generated")

    def _get_markdown_files(self, path: Path) -> List[Path]:
        """
        Get list of markdown files from path.

        Args:
            path: Input file or directory path

        Returns:
            List of markdown file paths
        """
        if path.is_file():
            if path.suffix.lower() in ['.md', '.markdown']:
                return [path]
            else:
                print(f"Warning: '{path}' is not a markdown file")
                return []
        elif path.is_dir():
            md_files = list(path.glob('*.md')) + list(path.glob('*.markdown'))
            return sorted(md_files)
        else:
            return []

    def _process_file(self, file_path: Path) -> List[Flashcard]:
        """
        Process a single markdown file.

        Args:
            file_path: Path to markdown file

        Returns:
            List of generated flashcards
        """
        # Check if AI extraction is requested
        if self.args.ai:
            return self._process_file_with_ai(file_path)

        # Standard extraction
        # Parse markdown
        parser = MarkdownParser(str(file_path))
        parsed_data = parser.parse()

        # Extract content
        config = self._build_extraction_config()
        extractor = ContentExtractor(parsed_data, config)
        extracted_items = extractor.extract_all()

        # Generate flashcards
        generator_config = self._build_generator_config()
        generator = FlashcardGenerator(generator_config)

        topic = parsed_data['metadata']['title']
        flashcards = generator.generate_from_extracted(
            extracted_items,
            parsed_data['metadata']['source_file'],
            topic
        )

        # Show statistics if requested
        if self.args.stats:
            stats = generator.get_statistics()
            self._print_statistics(file_path.name, stats)

        return flashcards

    def _process_file_with_ai(self, file_path: Path) -> List[Flashcard]:
        """
        Process a file using AI extraction.

        Args:
            file_path: Path to markdown file

        Returns:
            List of generated flashcards
        """
        try:
            # Initialize AI extractor
            ai_extractor = AIContentExtractor()

            if self.args.verbose:
                print(f"  Using AI extraction (model: {self.args.ai_model})...")

            # Extract using AI
            topic = file_path.stem.replace('_', ' ').title()
            extracted_items = ai_extractor.extract_from_file(
                str(file_path),
                topic
            )

            if self.args.verbose:
                print(f"  AI extracted {len(extracted_items)} potential concepts")

            # Generate flashcards
            generator_config = self._build_generator_config()
            generator = FlashcardGenerator(generator_config)

            flashcards = generator.generate_from_extracted(
                extracted_items,
                file_path.name,
                topic
            )

            # Show statistics if requested
            if self.args.stats:
                stats = generator.get_statistics()
                self._print_statistics(file_path.name, stats)

            return flashcards

        except ImportError:
            print("Error: anthropic package not installed.")
            print("Install it with: pip install anthropic")
            sys.exit(1)
        except ValueError as e:
            print(f"Error: {e}")
            print("\nTo use AI extraction, set your API key:")
            print("  export ANTHROPIC_API_KEY='your-api-key-here'")
            print("\nOr get an API key at: https://console.anthropic.com/")
            sys.exit(1)
        except Exception as e:
            print(f"Error during AI extraction: {e}")
            if self.args.verbose:
                import traceback
                traceback.print_exc()
            sys.exit(1)

    def _build_extraction_config(self) -> Dict[str, Any]:
        """Build configuration for content extraction."""
        config = {}

        if self.args.focus_headers:
            config['focus_headers'] = [
                h.strip() for h in self.args.focus_headers.split(',')
            ]

        if self.args.exclude_headers:
            config['exclude_headers'] = [
                h.strip() for h in self.args.exclude_headers.split(',')
            ]

        return config

    def _build_generator_config(self) -> Dict[str, Any]:
        """Build configuration for flashcard generation."""
        config = {
            'min_cards': self.args.min_cards,
        }

        if self.args.max_cards:
            config['max_cards'] = self.args.max_cards

        return config

    def _interactive_review(self, flashcards: List[Flashcard]) -> List[Flashcard]:
        """
        Interactive review of flashcards.

        Args:
            flashcards: List of flashcards to review

        Returns:
            Approved flashcards
        """
        print("\n" + "=" * 80)
        print("INTERACTIVE REVIEW MODE")
        print("=" * 80)
        print("Review each flashcard and choose: (a)ccept, (r)eject, (e)dit, (q)uit")
        print()

        approved = []

        for i, card in enumerate(flashcards, 1):
            print(f"\nCard {i}/{len(flashcards)}")
            print("-" * 80)
            print(f"Topic: {card.topic}")
            print(f"Type: {card.card_type}")
            print(f"\nQ: {card.front}")
            print(f"\nA: {card.back}")
            print("-" * 80)

            while True:
                choice = input("Action [a/r/e/q]: ").lower().strip()

                if choice == 'a':
                    approved.append(card)
                    break
                elif choice == 'r':
                    break
                elif choice == 'e':
                    card = self._edit_flashcard(card)
                    approved.append(card)
                    break
                elif choice == 'q':
                    print(f"\nReview stopped. Approved {len(approved)} card(s)")
                    return approved
                else:
                    print("Invalid choice. Please enter a, r, e, or q")

        print(f"\nReview complete. Approved {len(approved)}/{len(flashcards)} card(s)")
        return approved

    def _edit_flashcard(self, card: Flashcard) -> Flashcard:
        """
        Edit a flashcard interactively.

        Args:
            card: Flashcard to edit

        Returns:
            Edited flashcard
        """
        print("\nEdit flashcard (press Enter to keep current value):")

        new_front = input(f"Front [{card.front}]: ").strip()
        if new_front:
            card.front = new_front

        new_back = input(f"Back [{card.back}]: ").strip()
        if new_back:
            card.back = new_back

        return card

    def _preview_flashcards(self, flashcards: List[Flashcard]) -> None:
        """
        Preview flashcards without exporting.

        Args:
            flashcards: List of flashcards to preview
        """
        print("\n" + "=" * 80)
        print(f"PREVIEW: {len(flashcards)} FLASHCARD(S)")
        print("=" * 80)

        for i, card in enumerate(flashcards, 1):
            print(f"\nCard #{i}")
            print("-" * 80)
            print(f"Topic: {card.topic} | Type: {card.card_type} | Priority: {card.priority}")
            print(f"\nQ: {card.front}")
            print(f"\nA: {card.back}")

        print("\n" + "=" * 80)

    def _export_flashcards(self, flashcards: List[Flashcard], source_files: List[Path]) -> None:
        """
        Export flashcards to file.

        Args:
            flashcards: List of flashcards to export
            source_files: List of source markdown files
        """
        output_path = Path(self.args.output)

        # Determine output file path
        if len(source_files) == 1:
            # Single file input
            if output_path.is_dir() or not output_path.suffix:
                # Output is a directory, create filename
                output_path = output_path / f"{source_files[0].stem}_flashcards.{self.args.format}"
        else:
            # Multiple files
            if output_path.is_dir() or not output_path.suffix:
                output_path = output_path / f"flashcards.{self.args.format}"

        # Export
        try:
            export_flashcards(flashcards, str(output_path), self.args.format)
            print(f"Exported to: {output_path}")
        except Exception as e:
            print(f"Error exporting flashcards: {e}")
            sys.exit(1)

    def _print_statistics(self, filename: str, stats: Dict[str, Any]) -> None:
        """
        Print statistics about generated flashcards.

        Args:
            filename: Source file name
            stats: Statistics dictionary
        """
        print(f"\n  Statistics for {filename}:")
        print(f"    Total generated: {stats['total_generated']}")
        print(f"    Total rejected: {stats['total_rejected']}")
        print(f"    Acceptance rate: {stats['acceptance_rate']:.1%}")

        if stats['by_type']:
            print(f"    By type: {stats['by_type']}")

        if stats['by_priority']:
            print(f"    By priority: {stats['by_priority']}")


def main():
    """Main entry point."""
    cli = FlashcardGeneratorCLI()
    try:
        cli.run()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        if hasattr(cli, 'args') and cli.args and cli.args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
