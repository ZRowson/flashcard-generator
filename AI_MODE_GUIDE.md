# AI-Powered Flashcard Generation Guide

The flashcard generator now supports AI-powered extraction that can intelligently identify important concepts **without requiring any markdown formatting**.

## Why Use AI Mode?

**Standard Mode** requires:
- Properly formatted markdown headers (`#`, `##`)
- Bold text (`**important**`) to mark key concepts
- Clear definition patterns ("X is Y", "X means Z")

**AI Mode** works with:
- Unformatted notes
- Any text structure
- Automatically identifies key concepts
- No markup required

## Setup

### 1. Install the AI Dependencies

```bash
pip install anthropic
```

### 2. Get an Anthropic API Key

1. Visit https://console.anthropic.com/
2. Sign up or log in
3. Go to API Keys section
4. Create a new API key
5. Copy the key (starts with `sk-ant-...`)

### 3. Set Your API Key

**On Windows (PowerShell):**
```powershell
$env:ANTHROPIC_API_KEY="your-api-key-here"
```

**On Windows (Command Prompt):**
```cmd
set ANTHROPIC_API_KEY=your-api-key-here
```

**On Mac/Linux:**
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

**Permanent Setup (recommended):**

Add to your system environment variables or shell profile:
- Windows: System Properties → Environment Variables
- Mac/Linux: Add to `~/.bashrc` or `~/.zshrc`

```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

## Usage

### Basic AI Extraction

```bash
python flashcard_generator.py notes.md -o flashcards.json --ai
```

### With Preview

```bash
python flashcard_generator.py notes.md -o flashcards.json --ai --preview
```

### With Statistics

```bash
python flashcard_generator.py notes.md -o flashcards.json --ai --stats -v
```

### Interactive Review

```bash
python flashcard_generator.py notes.md -o flashcards.json --ai --interactive
```

### Choose a Different Model

```bash
python flashcard_generator.py notes.md -o flashcards.json --ai --ai-model claude-3-5-sonnet-20241022
```

Available models:
- `claude-3-5-sonnet-20241022` (default - best balance)
- `claude-3-opus-20240229` (most capable, slower, more expensive)
- `claude-3-haiku-20240307` (fastest, cheapest, less capable)

## How It Works

1. **Reads your notes** - No formatting required
2. **Sends to Claude AI** - AI analyzes the content
3. **Identifies concepts** - Determines what's important
4. **Extracts definitions** - Creates term-definition pairs
5. **Returns flashcards** - Quality-controlled and ready to use

The AI looks for:
- Key terms and definitions
- Important concepts and explanations
- Facts worth memorizing
- Principles and rules
- Comparisons and distinctions

## Cost

Anthropic charges per token (roughly per word):

**Approximate costs:**
- Small note file (1-2 pages): $0.01 - $0.03
- Medium file (5-10 pages): $0.05 - $0.15
- Large file (20+ pages): $0.20 - $0.50

**Tips to reduce costs:**
- Use `--max-cards` to limit output
- Use haiku model for simple notes: `--ai-model claude-3-haiku-20240307`
- Process only important sections

Check current pricing at: https://www.anthropic.com/pricing

## Comparison: Standard vs AI Mode

### Standard Mode
✅ Free (no API costs)
✅ Fast
✅ Predictable
✅ Works offline
❌ Requires formatted notes
❌ Misses unmarked concepts

### AI Mode
✅ Works with any text format
✅ Identifies concepts without markup
✅ More comprehensive extraction
✅ Better context understanding
❌ Costs money (API fees)
❌ Requires internet
❌ Slower

## Example: Unformatted Notes

This will work in AI mode but NOT in standard mode:

```markdown
- Computer industry develops very quickly
- rapid development allows impossible things to happen

Classes of Computing Applications:
- Personal computers: designed for individual use
  - provides good performance at low cost
  - executes 3rd party software
- Servers: used for running programs for multiple users
  - usually accessed via network
  - oriented to carry large workloads
```

**Standard mode:** Generates 0 flashcards (no headers, no bold)
**AI mode:** Generates 5-10+ flashcards (identifies key concepts automatically)

## Troubleshooting

### "API key required" error

Make sure you've set the environment variable:
```bash
echo $ANTHROPIC_API_KEY  # Should show your key
```

If empty, set it again following the setup instructions above.

### "anthropic package not installed" error

Install it:
```bash
pip install anthropic
```

### "Rate limit exceeded" error

You're making too many requests too quickly. Wait a minute and try again, or:
- Process files one at a time
- Use a paid API plan with higher limits

### Low quality flashcards

Try:
- Use `--interactive` mode to review and reject bad cards
- Use a more capable model: `--ai-model claude-3-opus-20240229`
- Provide better structured notes (AI still benefits from organization)

## Best Practices

1. **Start with interactive mode** to see what AI generates
2. **Use preview first** before committing to export
3. **Review statistics** to understand acceptance rates
4. **Combine with standard mode** - use AI for unformatted notes, standard for well-formatted ones
5. **Set max-cards** to control costs and avoid overwhelm

## Example Workflow

```bash
# Step 1: Preview what AI will generate
python flashcard_generator.py my_notes.md -o flashcards.json --ai --preview

# Step 2: If looks good, generate with interactive review
python flashcard_generator.py my_notes.md -o flashcards.json --ai --interactive --max-cards 30

# Step 3: Export final approved cards
# (automatically done after interactive review)

# Step 4: Import into Anki or your study tool
```

## Privacy & Data

When using AI mode:
- Your notes are sent to Anthropic's API
- Anthropic's privacy policy applies
- Data is not used to train models (per Anthropic's policy)
- Consider this for sensitive/confidential notes

For sensitive material, use standard mode with local processing only.

## Support

If you encounter issues:
1. Check that your API key is set correctly
2. Verify you have internet connection
3. Ensure anthropic package is installed
4. Try with `-v` flag for verbose output
5. Check your API usage/credits at https://console.anthropic.com/

## Quick Reference

```bash
# Install
pip install anthropic

# Set key (Windows PowerShell)
$env:ANTHROPIC_API_KEY="sk-ant-..."

# Basic usage
python flashcard_generator.py notes.md -o cards.json --ai

# Full featured
python flashcard_generator.py notes.md -o cards.json --ai --interactive --stats -v --max-cards 25
```
