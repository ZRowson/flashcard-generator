"""
Unit tests for flashcard generator module.
"""

import unittest
from src.flashcard_generator import Flashcard, FlashcardGenerator


class TestFlashcard(unittest.TestCase):
    """Test cases for Flashcard class."""

    def test_flashcard_creation(self):
        """Test creating a flashcard."""
        card = Flashcard(
            front="What is Python?",
            back="A programming language",
            card_type="definition",
            topic="Programming",
            source="test.md"
        )

        self.assertEqual(card.front, "What is Python?")
        self.assertEqual(card.back, "A programming language")
        self.assertEqual(card.card_type, "definition")

    def test_flashcard_to_dict(self):
        """Test converting flashcard to dictionary."""
        card = Flashcard(
            front="Test question",
            back="Test answer",
            card_type="concept",
            topic="Testing",
            source="test.md"
        )

        card_dict = card.to_dict()

        self.assertIn('front', card_dict)
        self.assertIn('back', card_dict)
        self.assertEqual(card_dict['front'], "Test question")


class TestFlashcardGenerator(unittest.TestCase):
    """Test cases for FlashcardGenerator."""

    def test_generate_from_definition(self):
        """Test generating flashcard from definition."""
        generator = FlashcardGenerator()

        extracted_items = [{
            'type': 'definition',
            'term': 'Python',
            'definition': 'A high-level programming language',
            'topic': 'Programming',
            'priority': 'high',
            'source_text': '**Python** is a high-level programming language'
        }]

        cards = generator.generate_from_extracted(extracted_items, "test.md")

        self.assertEqual(len(cards), 1)
        self.assertEqual(cards[0].card_type, 'definition')
        self.assertIn('Python', cards[0].front)

    def test_duplicate_removal(self):
        """Test that duplicate flashcards are removed."""
        generator = FlashcardGenerator()

        card1 = Flashcard(
            front="What is Python?",
            back="A programming language",
            card_type="definition",
            topic="Test",
            source="test.md"
        )

        card2 = Flashcard(
            front="What is Python?",
            back="A programming language",
            card_type="definition",
            topic="Test",
            source="test.md"
        )

        cards = generator._remove_duplicates([card1, card2])

        self.assertEqual(len(cards), 1)

    def test_quality_assessment(self):
        """Test quality assessment of flashcards."""
        generator = FlashcardGenerator()

        # Good quality card
        good_card = Flashcard(
            front="What is encapsulation?",
            back="The bundling of data and methods within a single unit",
            card_type="definition",
            topic="OOP",
            source="test.md"
        )

        score, reason = generator._assess_quality(good_card)
        self.assertGreater(score, 0.5)

        # Poor quality card (too short)
        poor_card = Flashcard(
            front="What is it?",
            back="Thing",
            card_type="definition",
            topic="Test",
            source="test.md"
        )

        score, reason = generator._assess_quality(poor_card)
        self.assertLess(score, 0.6)


if __name__ == '__main__':
    unittest.main()
