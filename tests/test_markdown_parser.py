"""
Unit tests for markdown parser module.
"""

import unittest
import tempfile
from pathlib import Path
from src.markdown_parser import MarkdownParser


class TestMarkdownParser(unittest.TestCase):
    """Test cases for MarkdownParser."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()

    def create_temp_file(self, content: str) -> str:
        """Create a temporary markdown file."""
        temp_file = Path(self.temp_dir) / "test.md"
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(content)
        return str(temp_file)

    def test_parse_basic_markdown(self):
        """Test parsing basic markdown structure."""
        content = """# Test Document

## Section 1

This is a paragraph.

## Section 2

- List item 1
- List item 2
"""
        file_path = self.create_temp_file(content)
        parser = MarkdownParser(file_path)
        result = parser.parse()

        self.assertIn('metadata', result)
        self.assertIn('sections', result)
        self.assertEqual(result['metadata']['title'], 'Test Document')
        self.assertEqual(len(result['sections']), 3)  # H1 + 2 H2 sections

    def test_extract_bold_text(self):
        """Test extracting bold text."""
        text = "This is **bold text** and this is **also bold**"
        bold_items = MarkdownParser.extract_bold_text(text)

        self.assertEqual(len(bold_items), 2)
        self.assertIn('bold text', bold_items)
        self.assertIn('also bold', bold_items)

    def test_extract_text_removes_formatting(self):
        """Test that extract_text removes markdown formatting."""
        text = "This is **bold** and *italic* and `code`"
        clean = MarkdownParser.extract_text(text)

        self.assertEqual(clean, "This is bold and italic and code")

    def test_detect_emphasis(self):
        """Test detecting emphasis markers."""
        parser = MarkdownParser("")

        # Test bold detection
        emphasis = parser._detect_emphasis("This is **bold**")
        self.assertTrue(emphasis['bold'])

        # Test italic detection
        emphasis = parser._detect_emphasis("This is *italic*")
        self.assertTrue(emphasis['italic'])

        # Test code detection
        emphasis = parser._detect_emphasis("This is `code`")
        self.assertTrue(emphasis['code'])


if __name__ == '__main__':
    unittest.main()
