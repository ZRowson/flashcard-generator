# Flashcard Generator

A powerful command-line application that automatically generates flashcards from markdown notes. Perfect for students who want to create study materials from their class notes efficiently.

## Features

- **Automatic Extraction**: Intelligently identifies key concepts, definitions, and important information
- **AI-Powered Mode**: Use Claude AI to extract concepts from ANY notes without markup (optional)
- **Multiple Card Types**: Supports definition cards, concept explanations, and question-answer pairs
- **Smart Prioritization**: Prioritizes content marked as important (bold text, headers)
- **Quality Controls**: Filters out duplicate, vague, or low-quality flashcards
- **Multiple Export Formats**: Export to JSON, CSV, Anki, or plain text
- **Interactive Mode**: Review and approve flashcards before exporting
- **Batch Processing**: Process multiple markdown files at once
- **Customizable**: Focus on specific sections, limit card count, and more

## Two Modes

### Standard Mode (Default)
- **Free** - no API costs
- **Fast** - instant processing
- **Offline** - works without internet
- Requires formatted markdown (headers, bold text)

### AI Mode (Optional)
- **Works with ANY text** - no formatting required
- **Intelligent extraction** - understands context
- **Identifies unmarked concepts** automatically
- Requires Anthropic API key (costs ~$0.01-0.05 per file)

[See AI Mode Guide](AI_MODE_GUIDE.md) for setup and usage.

## Installation

### Basic Installation (Standard Mode)
1. Clone or download this repository
2. Ensure you have Python 3.7 or higher installed
3. No external dependencies required!

### AI Mode Installation (Optional)
```bash
pip install anthropic
export ANTHROPIC_API_KEY='your-api-key-here'
```
See [AI_MODE_GUIDE.md](AI_MODE_GUIDE.md) for detailed setup.

## Quick Start

### Basic Usage

Process a single markdown file:
```bash
python flashcard_generator.py notes/lecture1.md -o output/flashcards.json
```

Process all markdown files in a directory:
```bash
python flashcard_generator.py notes/ -o output/flashcards.json
```

### AI-Powered Extraction (for unformatted notes)

Use AI mode to extract from ANY text without formatting:
```bash
python flashcard_generator.py notes/unformatted.md -o output/flashcards.json --ai
```

See [AI_MODE_GUIDE.md](AI_MODE_GUIDE.md) for setup instructions.

### Export Formats

Export to different formats using the `--format` option:

```bash
# JSON format (default)
python flashcard_generator.py notes/lecture1.md -o output/cards.json --format json

# CSV format (for spreadsheets)
python flashcard_generator.py notes/lecture1.md -o output/cards.csv --format csv

# Anki format (for Anki import)
python flashcard_generator.py notes/lecture1.md -o output/cards.txt --format anki

# Plain text (human-readable)
python flashcard_generator.py notes/lecture1.md -o output/cards.txt --format txt
```

### Interactive Mode

Review flashcards before exporting:
```bash
python flashcard_generator.py notes/lecture1.md -o output/cards.json --interactive
```

In interactive mode, you can:
- **Accept** (a) - Include the flashcard
- **Reject** (r) - Skip the flashcard
- **Edit** (e) - Modify the flashcard before accepting
- **Quit** (q) - Stop reviewing and export approved cards

### Preview Mode

Preview flashcards without saving:
```bash
python flashcard_generator.py notes/lecture1.md -o output/cards.json --preview
```

### Customization Options

Limit the number of flashcards:
```bash
python flashcard_generator.py notes/ -o output/ --max-cards 50
```

Focus on specific sections:
```bash
python flashcard_generator.py notes/lecture1.md -o output/cards.json \
  --focus-headers "Key Concepts,Definitions,Important Terms"
```

Exclude certain sections:
```bash
python flashcard_generator.py notes/lecture1.md -o output/cards.json \
  --exclude-headers "Examples,References"
```

Show statistics:
```bash
python flashcard_generator.py notes/ -o output/ --stats -v
```

## Input Format

The application works best with well-structured markdown notes. Here's an example:

```markdown
# Chapter 5: Object-Oriented Programming

## Key Concepts

**Encapsulation** is the bundling of data and methods that operate on that data within a single unit (class).

**Inheritance** allows a class to inherit properties and methods from another class, promoting code reuse.

## Important Principles

- Polymorphism enables objects of different classes to be treated as objects of a common parent class
- Abstraction involves hiding complex implementation details and showing only necessary features
- Classes serve as blueprints for creating objects

## Examples

[Examples are typically excluded from flashcard generation]
```

### Best Practices for Note-Taking

To get the best flashcards:

1. **Use bold** for important terms and concepts
2. **Write clear definitions** using phrases like "X is...", "X means...", "X refers to..."
3. **Organize with headers** to categorize content
4. **Use lists** for related concepts
5. **Keep it concise** - avoid very long paragraphs

## Output Formats

### JSON Format
```json
[
  {
    "front": "What is encapsulation in OOP?",
    "back": "The bundling of data and methods that operate on that data within a single unit (class)",
    "type": "definition",
    "topic": "Object-Oriented Programming",
    "source": "lecture1.md",
    "priority": "high",
    "created_date": "2024-01-01T12:00:00"
  }
]
```

### CSV Format
```
front,back,type,topic,source,priority,created_date
"What is encapsulation?","The bundling of data and methods...","definition","OOP","lecture1.md","high","2024-01-01T12:00:00"
```

### Anki Format
Tab-separated format ready for Anki import:
```
What is encapsulation?	The bundling of data and methods within a single unit	OOP definition
```

### Plain Text Format
```
================================================================================
FLASHCARDS
================================================================================

Card #1
--------------------------------------------------------------------------------
Topic: Object-Oriented Programming
Type: definition
Priority: high

Q: What is encapsulation?

A: The bundling of data and methods that operate on that data within a single unit (class)

================================================================================
```

## Command-Line Options

```
usage: flashcard_generator.py [-h] -o OUTPUT [--format {json,csv,anki,txt,text}]
                              [--min-cards MIN_CARDS] [--max-cards MAX_CARDS]
                              [--focus-headers FOCUS_HEADERS]
                              [--exclude-headers EXCLUDE_HEADERS]
                              [--interactive] [--preview] [-v] [--stats]
                              input

positional arguments:
  input                 Input markdown file or directory

options:
  -h, --help            show this help message and exit
  -o OUTPUT, --output OUTPUT
                        Output file or directory
  --format {json,csv,anki,txt,text}
                        Output format (default: json)
  --min-cards MIN_CARDS
                        Minimum number of flashcards to generate per file
  --max-cards MAX_CARDS
                        Maximum number of flashcards to generate per file
  --focus-headers FOCUS_HEADERS
                        Comma-separated list of header names to focus on
  --exclude-headers EXCLUDE_HEADERS
                        Comma-separated list of header names to exclude
  --interactive         Interactive mode to review and approve flashcards
  --preview             Preview generated flashcards without exporting
  -v, --verbose         Verbose output
  --stats               Show statistics after generation
```

## Project Structure

```
flashcards/
├── flashcard_generator.py      # Main CLI application
├── src/
│   ├── __init__.py
│   ├── markdown_parser.py      # Markdown parsing
│   ├── content_extractor.py    # Content extraction
│   ├── flashcard_generator.py  # Flashcard generation
│   └── exporters.py            # Export functionality
├── tests/
│   ├── __init__.py
│   ├── test_markdown_parser.py
│   └── test_flashcard_generator.py
├── examples/                    # Example markdown files
├── output/                      # Output directory
└── README.md
```

## Running Tests

Run the unit tests:
```bash
python -m unittest discover tests
```

Run specific test file:
```bash
python -m unittest tests.test_markdown_parser
```

## How It Works

1. **Parse**: Reads markdown files and extracts structured content (headers, paragraphs, lists)
2. **Extract**: Identifies key concepts using pattern matching for definitions and important markers
3. **Generate**: Creates flashcard pairs from extracted content
4. **Filter**: Applies quality controls to remove duplicates and low-quality cards
5. **Export**: Saves flashcards in the desired format

## Quality Controls

The application automatically:
- Removes duplicate flashcards
- Filters cards that are too vague or too obvious
- Prioritizes content marked with bold or in important sections
- Validates that questions and answers are meaningful
- Ensures cards meet minimum quality thresholds

## Importing to Anki

To import flashcards into Anki:

1. Generate flashcards in Anki format:
   ```bash
   python flashcard_generator.py notes/ -o output/cards.txt --format anki
   ```

2. In Anki: File → Import
3. Select the generated `.txt` file
4. Configure import settings:
   - Fields separated by: Tab
   - Field 1 → Front
   - Field 2 → Back
   - Field 3 → Tags

## Tips and Tricks

1. **Use `--preview`** to see what will be generated before committing to export
2. **Use `--interactive`** for your most important notes to ensure quality
3. **Use `--focus-headers`** to generate cards only from specific sections
4. **Use `--stats`** to see how many cards were accepted vs. rejected
5. **Start with `--max-cards 20`** to avoid overwhelming yourself with too many cards

## Troubleshooting

**No flashcards generated?**
- Check that your markdown uses bold text or clear definition patterns
- Try using `--verbose` to see what's being processed
- Use `--stats` to see rejection reasons

**Too many low-quality cards?**
- Use `--interactive` mode to review and filter
- Add `--focus-headers` to target specific sections
- Improve your notes with clearer definitions and bold keywords

**Can't find the output file?**
- Check the path you specified with `-o`
- Use absolute paths if relative paths aren't working
- The `output/` directory is created automatically

## License

This project is provided as-is for educational purposes.

## Contributing

Feel free to submit issues or pull requests to improve the application!

## Future Enhancements

Potential improvements:
- GUI interface
- Support for images in flashcards
- Integration with more flashcard apps
- Machine learning for better content extraction
- Support for other input formats (PDF, HTML, etc.)
