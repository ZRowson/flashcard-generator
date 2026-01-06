# Quick Setup Guide for AI Mode

## You're Ready to Test!

The AI extraction feature is now installed and ready to use with your `1.1 Introduction.md` file.

## Next Steps

### 1. Set Your API Key

You need an Anthropic API key. If you don't have one:

1. Go to https://console.anthropic.com/
2. Sign up (free credits available for new users)
3. Navigate to API Keys
4. Create a new key
5. Copy it (starts with `sk-ant-...`)

### 2. Set the Environment Variable

**Windows PowerShell:**
```powershell
$env:ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

**Windows Command Prompt:**
```cmd
set ANTHROPIC_API_KEY=sk-ant-your-key-here
```

**Mac/Linux:**
```bash
export ANTHROPIC_API_KEY='sk-ant-your-key-here'
```

### 3. Test with Your File

```bash
cd "C:\Users\zacha\OneDrive\Documents\SuperFunTimesWithGriffin\flashcards"

# Preview mode (see what will be generated)
python flashcard_generator.py "examples/1.1 Introduction.md" -o "output/1.1_flashcards.json" --ai --preview

# Generate with stats
python flashcard_generator.py "examples/1.1 Introduction.md" -o "output/1.1_flashcards.json" --ai --stats -v

# Interactive mode (review each card)
python flashcard_generator.py "examples/1.1 Introduction.md" -o "output/1.1_flashcards.json" --ai --interactive
```

## What to Expect

Your `1.1 Introduction.md` file has:
- No proper markdown headers
- Unformatted bullet points
- Mix of concepts and explanations

**With Standard Mode:** 0 flashcards generated
**With AI Mode:** Should generate 15-30+ flashcards automatically!

The AI will identify concepts like:
- "Personal computers"
- "Servers"
- "Embedded computers"
- "Cloud Computing"
- "Software as a Service (SaaS)"
- And more...

## Cost Estimate

For your `1.1 Introduction.md` file (about 2-3 pages):
- Estimated cost: $0.02 - $0.05
- Uses Claude 3.5 Sonnet by default

## Troubleshooting

If you get "API key required":
```bash
# Check if key is set
echo $env:ANTHROPIC_API_KEY  # PowerShell
echo %ANTHROPIC_API_KEY%     # CMD
echo $ANTHROPIC_API_KEY      # Mac/Linux
```

If empty, set it again following step 2 above.

## Full Documentation

See [AI_MODE_GUIDE.md](AI_MODE_GUIDE.md) for complete documentation including:
- Cost details
- Model options
- Best practices
- Troubleshooting
- Privacy considerations

## Ready to Test!

Once you have your API key set, run:

```bash
python flashcard_generator.py "examples/1.1 Introduction.md" -o "output/1.1_flashcards.json" --ai --preview
```

This will show you all the flashcards AI generates without saving them, so you can see the results risk-free!
