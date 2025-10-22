# Marketing Materials Quality Checker - Requirements Document

## 1. Project Overview

### 1.1 Purpose
Build an automated quality assurance system for marketing materials using DSPy (Declarative Self-improving Language Programs) framework integrated with Google Gemini to detect spelling, grammar, and syntax errors in image-based documents.

### 1.2 Problem Statement
Current prompt-based approach for checking marketing materials is inconsistent and produces unreliable results. The system needs to:
- Accurately identify critical errors (spelling, grammar, syntax)
- Ignore minor stylistic issues and formatting variations
- Handle domain-specific exceptions (company names, taglines, regulatory formats)
- Process image-based marketing materials (PDFs, JPGs, PNGs, etc.)

### 1.3 Technology Stack
- **Framework**: DSPy (Declarative Self-improving Language Programs)
- **LLM Provider**: Google Gemini (with vision capabilities for image processing)
- **Language**: Python 3.9+
- **Additional Libraries**:
  - DSPy framework
  - Google Generative AI SDK
  - PIL/Pillow (image processing)
  - PDF processing libraries (PyPDF2, pdf2image)

---

## 2. Functional Requirements

### 2.1 Input Processing

#### 2.1.1 Supported Input Formats
- Image formats: JPG, JPEG, PNG, WEBP
- Document formats: PDF (multi-page support)
- Maximum file size: 20MB per file
- Batch processing: Support for multiple files in a single run

#### 2.1.2 Image Preprocessing
- Automatic image quality validation
- OCR fallback for low-quality images (optional)
- Page extraction for multi-page PDFs

### 2.2 Error Detection Categories

#### 2.2.1 **MUST DETECT** - Critical Errors
1. **Spelling Errors**
   - Misspelled words (dictionary validation)
   - Typos and keyboard errors
   - Incorrect word usage (e.g., "their" vs "there")

2. **Grammar Issues**
   - Incorrect verb tenses
   - Missing required words
   - Major sentence structure problems
   - Plural/singular mismatches (when obvious)

3. **Syntax Problems**
   - Incomplete sentences (major fragments only)
   - Run-on sentences causing confusion
   - Missing critical punctuation (periods, question marks at sentence end)

#### 2.2.2 **MUST IGNORE** - Minor/Stylistic Issues
1. Comma placement and usage
2. Extra or missing spaces (single space variations)
3. Minor sentence fragments (intentional marketing style)
4. Incorrect or missing adjectives (subjective)
5. Accuracy and clarity concerns (subjective content review)
6. Its/their confusion (will be removed from ignore list - see exception)
7. Stray quotation marks (stylistic)
8. Greek vs Latin terminology differences
9. Subject-verb agreement inconsistencies (minor/stylistic)
10. Common short forms: "mins" for minutes, "sec" for seconds
11. Common idioms and colloquialisms
12. Marketing-specific language patterns (punchy, fragment-style copy)

### 2.3 Domain-Specific Exception Handling

#### 2.3.1 AIA-Specific Exceptions (Never Flag as Errors)

1. **Company Tagline**
   - Exact match: "Healthier, Longer, Better Lives"
   - Variations: "Healthier Longer Better Lives" (without commas)

2. **Company Logos**
   - Any text embedded in company logos (visual elements)
   - Logo taglines and slogans

3. **Regulatory Formats - Authorized Representative**
   - Pattern: `AIA Financial Advisers Private Limited (Reg. No. 201715016G)`
   - Pattern: `AIA Singapore Private Limited (Reg. No. 201106386R)`
   - Allow variations in spacing, parentheses placement
   - Validate: Registration number format (Reg. No. XXXXXXXXX)

4. **RNF (Representative Name Format)**
   - Pattern: `<Rep name> <RNF: XXXXXXXXX>`
   - Pattern: `<Rep name> of <RNF: XXXXXXXXX>`
   - Pattern: `<Rep name> - RNF: XXXXXXXXX`
   - Allow: Any name followed by RNF identifier with alphanumeric code

5. **Company Entity References**
   - "AIA FA Persons"
   - "AIA Financial Advisers"
   - Other AIA entity abbreviations

6. **Regulatory and Compliance Text**
   - Standard disclaimers
   - Terms and conditions boilerplate
   - Legal notices (may contain specialized formatting)

### 2.4 Output Requirements

#### 2.4.1 Error Report Structure
```json
{
  "file_name": "marketing_brochure_v2.pdf",
  "total_errors": 5,
  "error_summary": {
    "spelling_errors": 3,
    "grammar_errors": 1,
    "syntax_errors": 1
  },
  "errors": [
    {
      "type": "spelling",
      "severity": "high",
      "location": "Page 2, Paragraph 3",
      "found_text": "recieve",
      "suggestion": "receive",
      "context": "...you will recieve your benefits...",
      "confidence_score": 0.95
    }
  ],
  "processing_time_ms": 1250,
  "model_version": "gemini-1.5-pro"
}
```

#### 2.4.2 Summary Report
- Total errors by category
- Highlighted errors with visual markers (if possible)
- Suggested corrections with confidence scores
- Easy-to-read summary for quick correction

---

## 3. DSPy Implementation Requirements

### 3.1 DSPy Modules to Implement

#### 3.1.1 Image-to-Text Extraction Module
```python
class ImageTextExtractor(dspy.Module):
    """Extract text content from marketing images using Gemini Vision"""
    # Returns: Structured text with positional information
```

#### 3.1.2 Spelling Checker Module
```python
class SpellingChecker(dspy.Signature):
    """Identify spelling errors while respecting domain exceptions"""
    image_content = dspy.InputField(desc="Marketing material image")
    exceptions_list = dspy.InputField(desc="Domain-specific terms to ignore")
    spelling_errors = dspy.OutputField(desc="List of spelling mistakes with locations")
```

#### 3.1.3 Grammar Checker Module
```python
class GrammarChecker(dspy.Signature):
    """Detect major grammatical errors, ignore minor style issues"""
    text_content = dspy.InputField(desc="Extracted text from image")
    ignore_rules = dspy.InputField(desc="Grammar rules to skip")
    grammar_errors = dspy.OutputField(desc="Critical grammar mistakes only")
```

#### 3.1.4 Syntax Checker Module
```python
class SyntaxChecker(dspy.Signature):
    """Identify syntax problems in marketing copy"""
    text_content = dspy.InputField(desc="Extracted text")
    syntax_errors = dspy.OutputField(desc="Syntax issues found")
```

#### 3.1.5 Exception Handler Module
```python
class ExceptionFilter(dspy.Module):
    """Filter out false positives based on domain rules"""
    # Pre-defined exception patterns
    # Regex matching for RNF, Reg. No., taglines
    # Returns: Cleaned error list
```

#### 3.1.6 Quality Assurance Pipeline
```python
class MarketingQAPipeline(dspy.Module):
    """Main orchestration module"""
    def __init__(self):
        self.extractor = ImageTextExtractor()
        self.spell_check = dspy.ChainOfThought(SpellingChecker)
        self.grammar_check = dspy.ChainOfThought(GrammarChecker)
        self.syntax_check = dspy.ChainOfThought(SyntaxChecker)
        self.exception_filter = ExceptionFilter()
        self.reporter = ErrorReporter()
```

### 3.2 DSPy Optimization Requirements

#### 3.2.1 Training Data Collection
- Collect 50-100 sample marketing materials
- Manual annotation of errors
- Include both positive (error-free) and negative (with errors) examples
- Label exceptions that should NOT be flagged

#### 3.2.2 Few-Shot Examples
Create curated examples for:
- Spelling errors in marketing context
- Grammar errors that matter vs. stylistic choices
- Valid AIA-specific formats
- Common false positives to avoid

#### 3.2.3 Optimization Strategy
- Use `BootstrapFewShot` optimizer to improve accuracy
- Metric: F1 score on validation set
- Target: 90%+ precision, 85%+ recall on critical errors
- Minimize false positives on exception cases

---

## 4. Non-Functional Requirements

### 4.1 Performance
- **Processing Time**: < 3 seconds per standard marketing image (A4 size)
- **Batch Processing**: Support 10+ files concurrently
- **API Rate Limits**: Respect Gemini API quotas with retry logic

### 4.2 Accuracy Targets
- **Precision**: e 90% (minimize false positives)
- **Recall**: e 85% (catch most critical errors)
- **Exception Handling**: 100% accuracy on defined AIA exceptions

### 4.3 Scalability
- Handle images up to 4K resolution
- Support PDFs with up to 20 pages
- Configurable batch size for processing

### 4.4 Reliability
- Graceful error handling for API failures
- Retry mechanism with exponential backoff
- Validation of input files before processing

### 4.5 Maintainability
- Modular DSPy architecture
- Easy to add new exception rules
- Configuration file for domain-specific terms
- Logging for debugging and audit trails

---

## 5. Configuration Management

### 5.1 Exception Rules Configuration
Create a YAML/JSON config file:

```yaml
exceptions:
  company_taglines:
    - "Healthier, Longer, Better Lives"
    - "Healthier Longer Better Lives"

  company_entities:
    - "AIA Financial Advisers Private Limited"
    - "AIA Singapore Private Limited"
    - "AIA FA Persons"

  regulatory_patterns:
    - regex: ".*\\(Reg\\. No\\. \\d{9}[A-Z]\\)"
      description: "Singapore company registration format"
    - regex: ".*RNF:\\s*[A-Z0-9]+"
      description: "Representative name format"

  ignore_rules:
    - "comma_placement"
    - "extra_spaces"
    - "minor_fragments"
    - "short_forms"

  dictionary_additions:
    - "mins"
    - "sec"
    # Add AIA-specific terms
```

### 5.2 Gemini Model Configuration
```yaml
gemini_config:
  model: "gemini-1.5-pro-vision"
  temperature: 0.1  # Low for consistency
  max_tokens: 4096
  top_p: 0.95
  safety_settings:
    - category: "HARM_CATEGORY_HARASSMENT"
      threshold: "BLOCK_NONE"
```

---

## 6. Implementation Phases

### Phase 1: Foundation (Week 1-2)
- [ ] Set up DSPy with Gemini integration
- [ ] Implement basic image input handling
- [ ] Create ImageTextExtractor module
- [ ] Basic spelling checker with dictionary

### Phase 2: Core Detection (Week 3-4)
- [ ] Implement GrammarChecker module
- [ ] Implement SyntaxChecker module
- [ ] Build exception configuration system
- [ ] Create ExceptionFilter module

### Phase 3: DSPy Optimization (Week 5-6)
- [ ] Collect and annotate training data
- [ ] Create few-shot examples
- [ ] Run BootstrapFewShot optimization
- [ ] Evaluate and iterate on accuracy

### Phase 4: Production Ready (Week 7-8)
- [ ] Build comprehensive error reporter
- [ ] Add batch processing
- [ ] Implement API rate limiting
- [ ] Create CLI and/or web interface
- [ ] Documentation and testing

---

## 7. Success Metrics

### 7.1 Quantitative Metrics
- **Accuracy**: F1 score e 0.87 on test set
- **False Positive Rate**: < 10% on exception cases
- **Processing Speed**: < 3 sec/image average
- **User Correction Rate**: < 20% of flagged errors dismissed

### 7.2 Qualitative Metrics
- Marketing team satisfaction survey e 4/5
- Reduction in manual review time by e 60%
- Zero complaints about flagging company taglines/legal text

---

## 8. Future Enhancements (Out of Scope for V1)

1. **Advanced Features**
   - Brand voice consistency checking
   - Tone analysis (formal vs. casual)
   - Readability scoring
   - A/B testing suggestions

2. **Integration**
   - Slack/Teams bot integration
   - Google Drive/Dropbox connector
   - Adobe Creative Cloud plugin
   - Email attachment processing

3. **ML Improvements**
   - Custom fine-tuned model for AIA terminology
   - Active learning from user corrections
   - Multi-language support

4. **Reporting**
   - Visual diff showing errors on original image
   - Team performance dashboards
   - Historical error trend analysis

---

## 9. Dependencies and Prerequisites

### 9.1 Required APIs
- Google Gemini API access (with vision capabilities)
- API key with sufficient quota

### 9.2 Python Environment
```
dspy-ai>=2.0
google-generativeai>=0.3.0
pillow>=10.0.0
pdf2image>=1.16.0
pyyaml>=6.0
python-dotenv>=1.0.0
```

### 9.3 Development Tools
- Python 3.9+
- Git for version control
- Virtual environment (venv/conda)
- Testing framework (pytest)

---

## 10. Risk Assessment

| Risk | Impact | Mitigation |
|------|--------|------------|
| Gemini API rate limits | High | Implement caching, batch processing, retry logic |
| False positives on marketing copy | High | Extensive testing, user feedback loop, DSPy optimization |
| Low image quality OCR failures | Medium | Image quality validation, user warnings |
| Exception rules becoming outdated | Medium | Configuration file, easy update mechanism |
| DSPy learning curve | Medium | Start with simple modules, iterate |

---

## 11. Acceptance Criteria

The system will be considered complete when:

1.  Processes all supported image formats (JPG, PNG, PDF)
2.  Detects spelling, grammar, and syntax errors with e87% F1 score
3.  Never flags any of the defined AIA exceptions as errors (100% accuracy)
4.  Returns structured JSON output with error details
5.  Processes standard A4 images in < 3 seconds
6.  Includes comprehensive documentation and usage examples
7.  Marketing team approval after testing on 20 real-world samples

---

## Appendix A: Example Use Cases

### Use Case 1: Brochure Review
**Input**: PDF brochure (5 pages) with product details
**Expected**: Detect misspelled product benefits, grammatical errors in descriptions
**Should Ignore**: Company tagline "Healthier, Longer, Better Lives", regulatory text

### Use Case 2: Social Media Graphics
**Input**: PNG image with promotional text
**Expected**: Flag typos in call-to-action
**Should Ignore**: Intentional fragments like "Invest. Grow. Succeed."

### Use Case 3: Email Template
**Input**: JPG screenshot of email design
**Expected**: Detect grammar errors in body copy
**Should Ignore**: RNF format in signature, company registration details

---

## Appendix B: Contact and Support

**Project Owner**: AI Marketing Team
**Technical Lead**: [To be assigned]
**Expected Completion**: 8 weeks from project start
**Review Cycle**: Bi-weekly demos and feedback sessions
