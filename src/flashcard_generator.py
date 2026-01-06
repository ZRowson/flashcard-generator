"""
Flashcard Generation Module

Generates flashcards from extracted content with quality controls.
"""

import re
from typing import List, Dict, Any, Set
from difflib import SequenceMatcher
from datetime import datetime


class Flashcard:
    """Represents a single flashcard."""

    def __init__(
        self,
        front: str,
        back: str,
        card_type: str,
        topic: str,
        source: str,
        priority: str = 'medium',
        metadata: Dict[str, Any] = None
    ):
        """
        Initialize a flashcard.

        Args:
            front: Front of the card (question/term)
            back: Back of the card (answer/definition)
            card_type: Type of flashcard
            topic: Topic/subject area
            source: Source file name
            priority: Priority level
            metadata: Additional metadata
        """
        self.front = front
        self.back = back
        self.card_type = card_type
        self.topic = topic
        self.source = source
        self.priority = priority
        self.metadata = metadata or {}
        self.created_date = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """Convert flashcard to dictionary."""
        return {
            'front': self.front,
            'back': self.back,
            'type': self.card_type,
            'topic': self.topic,
            'source': self.source,
            'priority': self.priority,
            'created_date': self.created_date,
            'metadata': self.metadata
        }

    def __repr__(self) -> str:
        return f"Flashcard(front='{self.front[:30]}...', type='{self.card_type}')"


class FlashcardGenerator:
    """Generate flashcards from extracted content."""

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the flashcard generator.

        Args:
            config: Configuration options
        """
        self.config = config or {}
        self.min_cards = self.config.get('min_cards', 0)
        self.max_cards = self.config.get('max_cards', float('inf'))
        self.flashcards: List[Flashcard] = []
        self.rejected_cards: List[Dict[str, Any]] = []

    def generate_from_extracted(
        self,
        extracted_items: List[Dict[str, Any]],
        source_file: str,
        topic: str = None
    ) -> List[Flashcard]:
        """
        Generate flashcards from extracted content items.

        Args:
            extracted_items: List of extracted content items
            source_file: Name of source file
            topic: Optional topic override

        Returns:
            List of generated flashcards
        """
        cards = []

        for item in extracted_items:
            card = self._create_flashcard(item, source_file, topic)
            if card:
                cards.append(card)

        # Apply quality controls
        cards = self._apply_quality_controls(cards)

        # Limit number of cards
        cards = self._limit_cards(cards)

        self.flashcards.extend(cards)
        return cards

    def _create_flashcard(
        self,
        item: Dict[str, Any],
        source_file: str,
        topic_override: str = None
    ) -> Flashcard:
        """
        Create a flashcard from an extracted item.

        Args:
            item: Extracted content item
            source_file: Source file name
            topic_override: Optional topic override

        Returns:
            Flashcard instance or None
        """
        item_type = item.get('type')
        topic = topic_override or item.get('topic', 'General')
        priority = item.get('priority', 'medium')

        if item_type == 'definition':
            # Create definition-style card
            term = item['term']
            definition = item['definition']

            # Create question format
            front = f"What is {term}?" if not term.endswith('?') else term
            back = definition

            return Flashcard(
                front=front,
                back=back,
                card_type='definition',
                topic=topic,
                source=source_file,
                priority=priority,
                metadata={'original_term': term}
            )

        elif item_type == 'concept':
            # Create concept explanation card
            content = item['content']

            # Try to create a meaningful question
            front = f"Explain: {content[:50]}..." if len(content) > 50 else f"What is {content}?"
            back = content

            return Flashcard(
                front=front,
                back=back,
                card_type='concept',
                topic=topic,
                source=source_file,
                priority=priority
            )

        return None

    def _apply_quality_controls(self, cards: List[Flashcard]) -> List[Flashcard]:
        """
        Apply quality controls to filter and improve cards.

        Args:
            cards: List of flashcards

        Returns:
            Filtered list of flashcards
        """
        # Remove duplicates
        cards = self._remove_duplicates(cards)

        # Filter out low quality cards
        filtered_cards = []
        for card in cards:
            quality_score, reason = self._assess_quality(card)

            if quality_score >= 0.6:  # Threshold for acceptable quality
                filtered_cards.append(card)
            else:
                self.rejected_cards.append({
                    'card': card.to_dict(),
                    'reason': reason,
                    'quality_score': quality_score
                })

        return filtered_cards

    def _remove_duplicates(self, cards: List[Flashcard]) -> List[Flashcard]:
        """
        Remove duplicate and near-duplicate flashcards.

        Args:
            cards: List of flashcards

        Returns:
            List without duplicates
        """
        unique_cards = []
        seen_fronts: Set[str] = set()

        for card in cards:
            # Check exact duplicates
            if card.front.lower() in seen_fronts:
                continue

            # Check near-duplicates
            is_duplicate = False
            for existing_front in seen_fronts:
                similarity = self._calculate_similarity(
                    card.front.lower(),
                    existing_front
                )
                if similarity > 0.85:  # 85% similar
                    is_duplicate = True
                    break

            if not is_duplicate:
                unique_cards.append(card)
                seen_fronts.add(card.front.lower())

        return unique_cards

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two texts.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score (0-1)
        """
        return SequenceMatcher(None, text1, text2).ratio()

    def _assess_quality(self, card: Flashcard) -> tuple[float, str]:
        """
        Assess the quality of a flashcard.

        Args:
            card: Flashcard to assess

        Returns:
            Tuple of (quality_score, reason)
        """
        score = 1.0
        reasons = []

        # Check if too vague
        vague_terms = ['thing', 'stuff', 'something', 'this', 'that', 'it']
        front_lower = card.front.lower()
        back_lower = card.back.lower()

        if any(term in front_lower for term in vague_terms):
            score -= 0.2
            reasons.append("Front is vague")

        if any(term in back_lower for term in vague_terms):
            score -= 0.1
            reasons.append("Back is vague")

        # Check if too short
        if len(card.back) < 10:
            score -= 0.3
            reasons.append("Answer too short")

        # Check if too obvious (front and back very similar)
        if self._calculate_similarity(front_lower, back_lower) > 0.7:
            score -= 0.4
            reasons.append("Question and answer too similar")

        # Check if front is a proper question
        if not (card.front.endswith('?') or card.front.startswith('What') or
                card.front.startswith('How') or card.front.startswith('Why') or
                card.front.startswith('Explain') or card.front.startswith('Define')):
            score -= 0.1
            reasons.append("Front not in question format")

        reason_text = "; ".join(reasons) if reasons else "Good quality"
        return max(0.0, score), reason_text

    def _limit_cards(self, cards: List[Flashcard]) -> List[Flashcard]:
        """
        Limit the number of cards based on configuration.

        Args:
            cards: List of flashcards

        Returns:
            Limited list of flashcards
        """
        # Sort by priority
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        sorted_cards = sorted(
            cards,
            key=lambda c: priority_order.get(c.priority, 1)
        )

        # Apply max limit
        if len(sorted_cards) > self.max_cards:
            sorted_cards = sorted_cards[:int(self.max_cards)]

        return sorted_cards

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about generated flashcards.

        Returns:
            Dictionary of statistics
        """
        total_cards = len(self.flashcards)
        rejected_count = len(self.rejected_cards)

        type_counts = {}
        priority_counts = {}

        for card in self.flashcards:
            type_counts[card.card_type] = type_counts.get(card.card_type, 0) + 1
            priority_counts[card.priority] = priority_counts.get(card.priority, 0) + 1

        return {
            'total_generated': total_cards,
            'total_rejected': rejected_count,
            'acceptance_rate': total_cards / (total_cards + rejected_count) if (total_cards + rejected_count) > 0 else 0,
            'by_type': type_counts,
            'by_priority': priority_counts
        }

    def get_all_flashcards(self) -> List[Flashcard]:
        """Get all generated flashcards."""
        return self.flashcards

    def clear(self) -> None:
        """Clear all generated flashcards."""
        self.flashcards = []
        self.rejected_cards = []
