"""
Markdown Parser Module

Handles parsing of markdown files and extracting structured content.
"""

import re
from typing import List, Dict, Any
from pathlib import Path


class MarkdownParser:
    """Parse markdown files and extract structured content."""

    def __init__(self, file_path: str):
        """
        Initialize the parser with a markdown file.

        Args:
            file_path: Path to the markdown file
        """
        self.file_path = Path(file_path)
        self.content = ""
        self.lines = []

    def load_file(self) -> None:
        """Load the markdown file content."""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                self.content = f.read()
                self.lines = self.content.split('\n')
        except Exception as e:
            raise IOError(f"Error reading file {self.file_path}: {e}")

    def parse(self) -> Dict[str, Any]:
        """
        Parse the markdown content into structured data.

        Returns:
            Dictionary containing parsed sections and metadata
        """
        self.load_file()

        sections = self._extract_sections()
        metadata = self._extract_metadata()

        return {
            'metadata': metadata,
            'sections': sections,
            'raw_content': self.content
        }

    def _extract_metadata(self) -> Dict[str, Any]:
        """Extract metadata from the document."""
        # Extract title (first H1 header)
        title_match = re.search(r'^#\s+(.+)$', self.content, re.MULTILINE)
        title = title_match.group(1) if title_match else self.file_path.stem

        return {
            'title': title,
            'source_file': str(self.file_path.name)
        }

    def _extract_sections(self) -> List[Dict[str, Any]]:
        """
        Extract sections based on headers.

        Returns:
            List of sections with headers and content
        """
        sections = []
        current_section = None
        current_content = []

        for line in self.lines:
            # Check for headers
            header_match = re.match(r'^(#{1,6})\s+(.+)$', line)

            if header_match:
                # Save previous section
                if current_section:
                    current_section['content'] = '\n'.join(current_content)
                    current_section['parsed_content'] = self._parse_content_elements(current_content)
                    sections.append(current_section)

                # Start new section
                level = len(header_match.group(1))
                title = header_match.group(2)
                current_section = {
                    'level': level,
                    'title': title,
                    'content': '',
                    'parsed_content': []
                }
                current_content = []
            else:
                if current_section is not None:
                    current_content.append(line)

        # Add last section
        if current_section:
            current_section['content'] = '\n'.join(current_content)
            current_section['parsed_content'] = self._parse_content_elements(current_content)
            sections.append(current_section)

        return sections

    def _parse_content_elements(self, lines: List[str]) -> List[Dict[str, Any]]:
        """
        Parse individual content elements from lines.

        Args:
            lines: List of content lines

        Returns:
            List of parsed content elements
        """
        elements = []
        i = 0

        while i < len(lines):
            line = lines[i].strip()

            if not line:
                i += 1
                continue

            # Detect list items
            if re.match(r'^[-*+]\s+', line) or re.match(r'^\d+\.\s+', line):
                list_item = re.sub(r'^[-*+\d.]+\s+', '', line)
                elements.append({
                    'type': 'list_item',
                    'content': list_item,
                    'raw': line,
                    'emphasis': self._detect_emphasis(list_item)
                })

            # Detect code blocks
            elif line.startswith('```'):
                code_lines = []
                language = line[3:].strip()
                i += 1
                while i < len(lines) and not lines[i].strip().startswith('```'):
                    code_lines.append(lines[i])
                    i += 1
                elements.append({
                    'type': 'code_block',
                    'content': '\n'.join(code_lines),
                    'language': language
                })

            # Regular paragraph
            else:
                elements.append({
                    'type': 'paragraph',
                    'content': line,
                    'raw': line,
                    'emphasis': self._detect_emphasis(line)
                })

            i += 1

        return elements

    def _detect_emphasis(self, text: str) -> Dict[str, bool]:
        """
        Detect emphasis markers in text.

        Args:
            text: Text to analyze

        Returns:
            Dictionary of emphasis types found
        """
        return {
            'bold': bool(re.search(r'\*\*(.+?)\*\*', text)),
            'italic': bool(re.search(r'\*(.+?)\*', text) or re.search(r'_(.+?)_', text)),
            'code': bool(re.search(r'`(.+?)`', text))
        }

    @staticmethod
    def extract_text(text: str) -> str:
        """
        Remove markdown formatting from text.

        Args:
            text: Markdown formatted text

        Returns:
            Plain text without markdown formatting
        """
        # Remove bold
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        # Remove italic
        text = re.sub(r'\*(.+?)\*', r'\1', text)
        text = re.sub(r'_(.+?)_', r'\1', text)
        # Remove inline code
        text = re.sub(r'`(.+?)`', r'\1', text)
        # Remove links but keep text
        text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', text)

        return text.strip()

    @staticmethod
    def extract_bold_text(text: str) -> List[str]:
        """
        Extract bold text from markdown.

        Args:
            text: Markdown formatted text

        Returns:
            List of bold text segments
        """
        return re.findall(r'\*\*(.+?)\*\*', text)
