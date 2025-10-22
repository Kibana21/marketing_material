# Marketing Materials Quality Checker ✅

**DSPy-based system for automated spell, grammar, and syntax checking of marketing materials**

---

## 🚀 Quick Start

```bash
# Activate virtual environment
source .venv/bin/activate

# Check your marketing image
python marketing_qa.py material/your_image.jpg
```

**That's it!** You'll get a detailed error report in console and as JSON.

---

## 📂 Project Files

```
bpf/
├── marketing_qa.py       ⭐ Main program (DSPy + Gemini)
├── config.yaml           ⚙️  Exception rules configuration
├── example_usage.py      📚 Usage examples
├── requirements.txt      📦 Dependencies
├── .env                  🔑 API keys (GEMINI_API_KEY)
├── FINAL_README.md       📖 Complete documentation
├── SUMMARY.md            📋 Quick overview
└── requirement.md        📝 Original requirements
```

---

## ⚙️ What It Does

Automatically detects in marketing images:
- ✅ **Spelling errors** - Misspelled words, typos
- ✅ **Grammar errors** - Subject-verb agreement, tenses
- ✅ **Syntax errors** - Incomplete sentences, punctuation

While intelligently ignoring:
- ❌ Company taglines and legal text
- ❌ Minor stylistic issues
- ❌ Marketing-style fragments
- ❌ Short forms (mins, sec)

---

## 🏗️ Tech Stack

- **DSPy 3.0.3** - Structured LLM programming framework
- **Google Gemini 2.0 Flash** - Vision + language model
- **Pydantic** - Type-safe structured outputs
- **Python 3.12+** - Modern Python

### Key Architecture

```python
# Structured Pydantic outputs (not JSON strings!)
class SpellingError(BaseModel):
    word: str
    suggestion: str
    context: str

# DSPy signatures with ChainOfThought
class SpellingCheckerSignature(dspy.Signature):
    marketing_image: dspy.Image = dspy.InputField(...)
    result: SpellingCheckResult = dspy.OutputField(...)

# IMPORTANT: Must use dspy.Image.from_file()
dspy_image = dspy.Image.from_file(image_path)  # ✅ Correct
# NOT: checker(marketing_image=image_path)      # ❌ Causes hallucinations
```

---

## 📊 Example Output

```
============================================================
REPORT: brochure.jpg
============================================================

Total Errors Found: 3
  - Spelling: 2
  - Grammar:  1
  - Syntax:   0

Detailed Errors:
------------------------------------------------------------

1. [SPELLING] HIGH
   Found: Campain
   Suggestion: Campaign
   Context: Marketing Campain 2024
   Confidence: 90%

2. [SPELLING] HIGH
   Found: exclusvie
   Suggestion: exclusive
   Context: Join us for an exclusvie offer.
   Confidence: 90%

3. [GRAMMAR] MEDIUM
   Found: We is
   Suggestion: We are
   Context: We is excited to announce our new product!
   Confidence: 85%
```

---

## ⚙️ Configuration

Edit `config.yaml` to customize exceptions:

```yaml
exceptions:
  company_taglines:
    - "Your Company Slogan"

  company_entities:
    - "Your Company Name Ltd"

  dictionary_additions:
    - "productname"
    - "brandterm"
```

---

## 📚 Documentation

- **[FINAL_README.md](FINAL_README.md)** - Complete reference guide
- **[SUMMARY.md](SUMMARY.md)** - Quick project overview
- **[requirement.md](requirement.md)** - Original requirements

---

## 🎯 Usage Examples

### Command Line
```bash
python marketing_qa.py material/brochure.jpg
```

### Python Code
```python
from marketing_qa import check_marketing_material

report = check_marketing_material("image.jpg")
if report['total_errors'] == 0:
    print("✅ Ready to publish!")
```

### Batch Processing
```bash
for file in material/*.jpg; do
    python marketing_qa.py "$file"
done
```

---

## ✅ Status

**Production Ready** - All features working:
- ✅ No hallucinations (fixed with dspy.Image.from_file)
- ✅ Structured Pydantic outputs
- ✅ ChainOfThought reasoning
- ✅ Exception filtering
- ✅ JSON reports
- ✅ Tested and verified

---

## 🔑 Key Learning

**Image Handling Fix:**
```python
# ❌ WRONG - Causes hallucinations
result = checker(marketing_image=image_path)

# ✅ CORRECT - Works perfectly
dspy_image = dspy.Image.from_file(image_path)
result = checker(marketing_image=dspy_image)
```

This one change eliminated all hallucination issues!

---

## 🚀 Quick Commands

| Task | Command |
|------|---------|
| Check image | `python marketing_qa.py image.jpg` |
| Run examples | `python example_usage.py` |
| View config | `cat config.yaml` |
| Check report | `cat report_*.json` |

---

**Ready to use! Just activate your venv and run the checker.** 🎉

For complete documentation, see [FINAL_README.md](FINAL_README.md)
