"""
Content Extraction Module

Extracts key concepts, definitions, and important information from parsed markdown.
"""

import re
from typing import List, Dict, Any, Tuple
from src.markdown_parser import MarkdownParser


class ContentExtractor:
    """Extract potential flashcard content from parsed markdown."""

    # Patterns for detecting definitions
    DEFINITION_PATTERNS = [
        r'(.+?)\s+is\s+(?:defined\s+as\s+)?(.+)',
        r'(.+?)\s+means\s+(.+)',
        r'(.+?)\s+refers\s+to\s+(.+)',
        r'(.+?):\s+(.+)',
        r'(.+?)\s+are\s+(.+)',
    ]

    def __init__(self, parsed_data: Dict[str, Any], config: Dict[str, Any] = None):
        """
        Initialize the content extractor.

        Args:
            parsed_data: Parsed markdown data from MarkdownParser
            config: Configuration options for extraction
        """
        self.parsed_data = parsed_data
        self.config = config or {}
        self.focus_headers = self.config.get('focus_headers', [])
        self.exclude_headers = self.config.get('exclude_headers', ['example', 'examples'])

    def extract_all(self) -> List[Dict[str, Any]]:
        """
        Extract all potential flashcard content.

        Returns:
            List of extracted content items
        """
        extracted_items = []

        for section in self.parsed_data['sections']:
            # Skip excluded sections
            if self._should_skip_section(section):
                continue

            # Extract from section
            section_items = self._extract_from_section(section)
            extracted_items.extend(section_items)

        return extracted_items

    def _should_skip_section(self, section: Dict[str, Any]) -> bool:
        """
        Determine if a section should be skipped.

        Args:
            section: Section data

        Returns:
            True if section should be skipped
        """
        title_lower = section['title'].lower()

        # Check if section is in exclude list
        for exclude_term in self.exclude_headers:
            if exclude_term.lower() in title_lower:
                return True

        # If focus headers are specified, only process those
        if self.focus_headers:
            for focus_term in self.focus_headers:
                if focus_term.lower() in title_lower:
                    return False
            return True

        return False

    def _extract_from_section(self, section: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract content from a section.

        Args:
            section: Section data

        Returns:
            List of extracted items
        """
        items = []

        for element in section['parsed_content']:
            # Extract from paragraphs
            if element['type'] == 'paragraph':
                paragraph_items = self._extract_from_paragraph(
                    element['content'],
                    section['title']
                )
                items.extend(paragraph_items)

            # Extract from list items
            elif element['type'] == 'list_item':
                list_items = self._extract_from_list_item(
                    element['content'],
                    section['title'],
                    element['emphasis']
                )
                items.extend(list_items)

        return items

    def _extract_from_paragraph(self, text: str, topic: str) -> List[Dict[str, Any]]:
        """
        Extract content from a paragraph.

        Args:
            text: Paragraph text
            topic: Section topic

        Returns:
            List of extracted items
        """
        items = []

        # Extract bold terms (likely important)
        bold_terms = MarkdownParser.extract_bold_text(text)

        # Try to match definition patterns
        clean_text = MarkdownParser.extract_text(text)

        for pattern in self.DEFINITION_PATTERNS:
            match = re.match(pattern, clean_text, re.IGNORECASE)
            if match and len(match.groups()) >= 2:
                term = match.group(1).strip()
                definition = match.group(2).strip()

                # Clean up trailing punctuation
                definition = re.sub(r'[.;,]$', '', definition)

                if self._is_valid_definition(term, definition):
                    items.append({
                        'type': 'definition',
                        'term': term,
                        'definition': definition,
                        'topic': topic,
                        'priority': 'high' if bold_terms else 'medium',
                        'source_text': text
                    })
                    break  # Only match one pattern per paragraph

        return items

    def _extract_from_list_item(
        self,
        text: str,
        topic: str,
        emphasis: Dict[str, bool]
    ) -> List[Dict[str, Any]]:
        """
        Extract content from a list item.

        Args:
            text: List item text
            topic: Section topic
            emphasis: Emphasis markers

        Returns:
            List of extracted items
        """
        items = []
        clean_text = MarkdownParser.extract_text(text)

        # Try to match definition patterns
        for pattern in self.DEFINITION_PATTERNS:
            match = re.match(pattern, clean_text, re.IGNORECASE)
            if match and len(match.groups()) >= 2:
                term = match.group(1).strip()
                definition = match.group(2).strip()
                definition = re.sub(r'[.;,]$', '', definition)

                if self._is_valid_definition(term, definition):
                    priority = 'high' if any(emphasis.values()) else 'medium'
                    items.append({
                        'type': 'definition',
                        'term': term,
                        'definition': definition,
                        'topic': topic,
                        'priority': priority,
                        'source_text': text
                    })
                    return items

        # If no definition pattern, treat as concept
        if len(clean_text) > 10:  # Avoid very short items
            priority = 'high' if any(emphasis.values()) else 'low'
            items.append({
                'type': 'concept',
                'content': clean_text,
                'topic': topic,
                'priority': priority,
                'source_text': text
            })

        return items

    def _is_valid_definition(self, term: str, definition: str) -> bool:
        """
        Validate if a term-definition pair is suitable for a flashcard.

        Args:
            term: The term
            definition: The definition

        Returns:
            True if valid
        """
        # Term should be reasonable length
        if len(term) < 2 or len(term) > 100:
            return False

        # Definition should have substance
        if len(definition) < 5 or len(definition) > 500:
            return False

        # Avoid common false positives
        false_positive_starts = ['here', 'this', 'these', 'there', 'it', 'what', 'when', 'where']
        if term.lower().split()[0] in false_positive_starts:
            return False

        return True

    def get_extracted_by_priority(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get extracted items grouped by priority.

        Returns:
            Dictionary with priority levels as keys
        """
        all_items = self.extract_all()

        prioritized = {
            'high': [],
            'medium': [],
            'low': []
        }

        for item in all_items:
            priority = item.get('priority', 'medium')
            prioritized[priority].append(item)

        return prioritized

    def get_extracted_by_type(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get extracted items grouped by type.

        Returns:
            Dictionary with types as keys
        """
        all_items = self.extract_all()

        by_type = {
            'definition': [],
            'concept': []
        }

        for item in all_items:
            item_type = item.get('type', 'concept')
            if item_type in by_type:
                by_type[item_type].append(item)

        return by_type
