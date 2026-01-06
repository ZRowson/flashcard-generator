# Quick Start Guide

## Installation

1. Ensure Python 3.7+ is installed:
   ```bash
   python --version
   ```

2. No additional packages needed! Uses only Python standard library.

## Your First Flashcards

### Step 1: Try the Example

```bash
python flashcard_generator.py examples/oop_notes.md -o my_cards.json
```

This will create `my_cards.json` with flashcards from the example notes.

### Step 2: Preview Before Saving

```bash
python flashcard_generator.py examples/oop_notes.md -o my_cards.json --preview
```

This shows what flashcards will be generated without saving them.

### Step 3: Create Your Own Notes

Create a markdown file (e.g., `my_notes.md`):

```markdown
# My Study Notes

## Key Concepts

**Algorithm** is a step-by-step procedure for solving a problem.

**Recursion** is when a function calls itself to solve smaller instances of the same problem.

## Important Points

- Time complexity measures how runtime grows with input size
- Space complexity measures memory usage growth
```

### Step 4: Generate Your Flashcards

```bash
python flashcard_generator.py my_notes.md -o my_flashcards.json
```

## Common Commands

### JSON Export (default)
```bash
python flashcard_generator.py notes.md -o flashcards.json
```

### CSV Export (for Excel/Google Sheets)
```bash
python flashcard_generator.py notes.md -o flashcards.csv --format csv
```

### Anki Export (for Anki app)
```bash
python flashcard_generator.py notes.md -o flashcards.txt --format anki
```

### Process All Files in a Folder
```bash
python flashcard_generator.py my_notes_folder/ -o output/all_cards.json
```

### Interactive Review
```bash
python flashcard_generator.py notes.md -o flashcards.json --interactive
```

## Tips for Better Flashcards

1. **Use bold** for important terms:
   ```markdown
   **Polymorphism** is the ability to take many forms.
   ```

2. **Write clear definitions**:
   ```markdown
   **Variable** is a named storage location in memory.
   ```

3. **Use headers** to organize topics:
   ```markdown
   ## Data Types
   ## Control Structures
   ## Functions
   ```

4. **Use lists** for related concepts:
   ```markdown
   - Arrays store elements in contiguous memory
   - Linked lists use nodes with pointers
   ```

## Next Steps

- Read the full [README.md](README.md) for all features
- Run tests: `python -m unittest discover tests`
- Try `--help` for all options: `python flashcard_generator.py --help`
