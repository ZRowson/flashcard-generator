"""
AI-Powered Content Extraction Module

Uses Claude API to intelligently extract flashcard-worthy content from notes.
"""

import json
import os
from typing import List, Dict, Any, Optional
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


class AIContentExtractor:
    """Extract flashcard content using Claude AI."""

    EXTRACTION_PROMPT = """You are a flashcard generation expert. Analyze the following study notes and extract key concepts, definitions, and important information that would make good flashcards.

For each concept you identify, provide:
1. The term or concept name
2. The definition or explanation
3. The type (definition, concept, or question-answer)
4. A priority level (high, medium, low) based on importance

Focus on:
- Key terms and their definitions
- Important concepts and explanations
- Facts worth memorizing
- Principles and rules
- Comparisons and distinctions

Avoid:
- Examples unless they illustrate a key concept
- Meta-information about the course/book
- Overly specific details
- Redundant information

Return your response as a JSON array with this structure:
[
  {
    "term": "the concept or term",
    "definition": "the explanation or definition",
    "type": "definition|concept|qa",
    "priority": "high|medium|low",
    "context": "optional additional context"
  }
]

Here are the study notes:

"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the AI extractor.

        Args:
            api_key: Anthropic API key (or use ANTHROPIC_API_KEY env var)
        """
        if not ANTHROPIC_AVAILABLE:
            raise ImportError(
                "anthropic package is required for AI extraction. "
                "Install it with: pip install anthropic"
            )

        self.api_key = api_key or os.environ.get('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError(
                "API key required. Set ANTHROPIC_API_KEY environment variable "
                "or pass api_key parameter"
            )

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def extract_from_text(
        self,
        text: str,
        topic: str = "General",
        model: str = "claude-3-5-sonnet-20241022"
    ) -> List[Dict[str, Any]]:
        """
        Extract flashcard content from text using AI.

        Args:
            text: The study notes text
            topic: Optional topic/subject area
            model: Claude model to use

        Returns:
            List of extracted content items
        """
        # Prepare the prompt
        prompt = self.EXTRACTION_PROMPT + f"\n\n{text}\n\nTopic: {topic}"

        try:
            # Call Claude API
            message = self.client.messages.create(
                model=model,
                max_tokens=4096,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Extract JSON from response
            response_text = message.content[0].text

            # Try to parse JSON from the response
            extracted_items = self._parse_json_response(response_text)

            # Add source topic to each item
            for item in extracted_items:
                item['topic'] = topic
                item['extraction_method'] = 'ai'

            return extracted_items

        except Exception as e:
            print(f"Error during AI extraction: {e}")
            return []

    def _parse_json_response(self, response: str) -> List[Dict[str, Any]]:
        """
        Parse JSON from AI response.

        Args:
            response: Raw response text

        Returns:
            Parsed JSON array
        """
        # Try to find JSON array in the response
        try:
            # Try direct parsing first
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code block
            if "```json" in response:
                start = response.find("```json") + 7
                end = response.find("```", start)
                json_text = response[start:end].strip()
                return json.loads(json_text)
            elif "```" in response:
                start = response.find("```") + 3
                end = response.find("```", start)
                json_text = response[start:end].strip()
                return json.loads(json_text)
            else:
                # Try to find array brackets
                start = response.find("[")
                end = response.rfind("]") + 1
                if start != -1 and end != 0:
                    json_text = response[start:end]
                    return json.loads(json_text)

            raise ValueError("Could not parse JSON from AI response")

    def extract_from_file(
        self,
        file_path: str,
        topic: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Extract flashcard content from a file using AI.

        Args:
            file_path: Path to the file
            topic: Optional topic override

        Returns:
            List of extracted content items
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()

        # Use filename as topic if not provided
        if topic is None:
            from pathlib import Path
            topic = Path(file_path).stem

        return self.extract_from_text(text, topic)


def is_ai_extraction_available() -> bool:
    """Check if AI extraction is available."""
    return ANTHROPIC_AVAILABLE and os.environ.get('ANTHROPIC_API_KEY') is not None
