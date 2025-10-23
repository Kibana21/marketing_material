"""
Marketing Materials Quality Checker - V1 (Production Ready)

Uses DSPy with Google Gemini 2.0 Flash to detect spelling, grammar, and syntax
errors in marketing material images.

KEY FEATURES:
- Structured outputs using Pydantic models (type-safe)
- ChainOfThought reasoning for better accuracy
- Exception handling for company-specific content (taglines, legal text)
- Separate checkers for spelling, grammar, and syntax

IMPORTANT - Image Handling:
Must use dspy.Image.from_file(path) instead of passing path as string.
This prevents hallucinations and ensures accurate image analysis.

USAGE:
    python marketing_qa.py path/to/image.jpg

    Or in code:
    from marketing_qa import check_marketing_material
    report = check_marketing_material("image.jpg")

TECH STACK:
- DSPy 3.0.3 - Structured LLM programming
- Google Gemini 2.0 Flash - Vision + language model
- Pydantic - Type-safe structured outputs
"""

import os
import re
import yaml
import json
from typing import List, Dict, Any, Optional
from pathlib import Path

import dspy
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# Pydantic models for structured outputs
class SpellingError(BaseModel):
    """A single spelling error"""
    word: str = Field(description="The misspelled word")
    suggestion: str = Field(description="The correct spelling")
    context: str = Field(description="The sentence or phrase containing the error")


class GrammarError(BaseModel):
    """A single grammar error"""
    issue: str = Field(description="Description of the grammar issue")
    found_text: str = Field(description="The text with the grammar error")
    suggestion: str = Field(description="The corrected text")
    context: str = Field(description="The sentence or phrase containing the error")


class SyntaxError(BaseModel):
    """A single syntax error"""
    issue: str = Field(description="Description of the syntax issue")
    found_text: str = Field(description="The text with the syntax error")
    suggestion: str = Field(description="The corrected text")
    context: str = Field(description="The sentence or phrase containing the error")


class SpellingCheckResult(BaseModel):
    """Result from spelling check"""
    errors: List[SpellingError] = Field(default_factory=list, description="List of spelling errors found")


class GrammarCheckResult(BaseModel):
    """Result from grammar check"""
    errors: List[GrammarError] = Field(default_factory=list, description="List of grammar errors found")


class SyntaxCheckResult(BaseModel):
    """Result from syntax check"""
    errors: List[SyntaxError] = Field(default_factory=list, description="List of syntax errors found")


class ErrorItem:
    """Represents a single error found in the document (for final report)"""
    def __init__(self, type: str, severity: str, location: str, found_text: str,
                 suggestion: str, context: str, confidence_score: float):
        self.type = type
        self.severity = severity
        self.location = location
        self.found_text = found_text
        self.suggestion = suggestion
        self.context = context
        self.confidence_score = confidence_score


class ExceptionHandler:
    """Handles domain-specific exceptions that should not be flagged as errors"""

    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        self.taglines = self.config['exceptions']['company_taglines']
        self.entities = self.config['exceptions']['company_entities']
        self.patterns = self.config['exceptions']['regulatory_patterns']
        self.dictionary = self.config['exceptions']['dictionary_additions']

    def should_ignore_text(self, text: str) -> bool:
        """Check if text matches any exception pattern"""
        # Check taglines
        for tagline in self.taglines:
            if tagline.lower() in text.lower():
                return True

        # Check company entities
        for entity in self.entities:
            if entity.lower() in text.lower():
                return True

        # Check regex patterns
        for pattern_config in self.patterns:
            pattern = pattern_config['pattern']
            if re.search(pattern, text, re.IGNORECASE):
                return True

        return False

    def filter_errors(self, errors: List[ErrorItem]) -> List[ErrorItem]:
        """Filter out errors that match exception rules"""
        filtered = []
        for error in errors:
            # Check if the error text should be ignored
            if not self.should_ignore_text(error.found_text):
                # Check if it's a dictionary addition
                if error.type == "spelling" and error.found_text.lower() in [d.lower() for d in self.dictionary]:
                    continue
                filtered.append(error)
        return filtered


# DSPy Signatures using Image input field with structured outputs
class SpellingCheckerSignature(dspy.Signature):
    """Identify ONLY spelling errors (misspelled words) in the provided image.

    IMPORTANT: Look ONLY at the text visible in this specific image.

    Identify:
    - Misspelled words
    - Typos in individual words

    Do NOT report grammar or syntax issues - only pure spelling mistakes.
    Return an empty list if no spelling errors are found.
    """

    marketing_image: dspy.Image = dspy.InputField(desc="The marketing material image to analyze")
    result: SpellingCheckResult = dspy.OutputField(desc="Spelling errors found in THIS specific image")


class GrammarCheckerSignature(dspy.Signature):
    """Detect ONLY grammar errors (not spelling or syntax) from the provided image.

    IMPORTANT: Analyze ONLY the text visible in this specific image.

    Identify grammar issues:
    - Subject-verb agreement (e.g., "We is" should be "We are")
    - Incorrect verb tenses
    - Wrong word forms (but NOT spelling mistakes)

    Do NOT report:
    - Spelling errors (handle separately)
    - Syntax/punctuation issues
    - Issues listed in ignore_rules

    Return an empty list if no grammar errors are found.
    """

    marketing_image: dspy.Image = dspy.InputField(desc="The marketing material image to analyze")
    ignore_rules: str = dspy.InputField(desc="Grammar rules to ignore: comma placement, extra spaces, minor fragments, short forms, stray quotes")
    result: GrammarCheckResult = dspy.OutputField(desc="Grammar errors found in THIS specific image")


class SyntaxCheckerSignature(dspy.Signature):
    """Identify ONLY syntax and punctuation errors from the provided image.

    IMPORTANT: Look ONLY at the text in this specific image.

    Identify syntax issues:
    - Incomplete sentences (major issues only)
    - Run-on sentences
    - Missing critical punctuation (periods, question marks)

    Do NOT report:
    - Spelling errors
    - Grammar errors (subject-verb agreement, tenses)
    - Minor stylistic issues

    Return an empty list if no syntax errors are found.
    """

    marketing_image: dspy.Image = dspy.InputField(desc="The marketing material image to analyze")
    result: SyntaxCheckResult = dspy.OutputField(desc="Syntax errors found in THIS specific image")


class MarketingQAPipeline(dspy.Module):
    """Main pipeline for checking marketing materials"""

    def __init__(self, config_path: str = "config.yaml"):
        super().__init__()

        # Load config
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Initialize exception handler
        self.exception_handler = ExceptionHandler(config_path)

        # Initialize DSPy predictors
        self.spelling_checker = dspy.ChainOfThought(SpellingCheckerSignature)
        self.grammar_checker = dspy.ChainOfThought(GrammarCheckerSignature)
        self.syntax_checker = dspy.ChainOfThought(SyntaxCheckerSignature)

    def forward(self, image_path: str, verbose: bool = True) -> Dict[str, Any]:
        """
        Process an image and return quality check results

        Args:
            image_path: Path to the marketing material image
            verbose: Whether to print progress messages

        Returns:
            Dictionary with error report
        """
        # Convert image path to DSPy Image object
        if verbose:
            print(f"Processing image: {image_path}...")
        dspy_image = dspy.Image.from_file(image_path)

        # Step 1: Check for spelling errors
        if verbose:
            print("Checking spelling...")
        try:
            spelling_result = self.spelling_checker(marketing_image=dspy_image)
            spelling_errors = self._convert_spelling_errors(spelling_result.result)
        except Exception as e:
            if verbose:
                print(f"Warning: Spelling check failed: {e}")
            spelling_errors = []

        # Step 2: Check for grammar errors
        if verbose:
            print("Checking grammar...")
        try:
            ignore_rules = ", ".join(self.config['ignore_rules'])
            grammar_result = self.grammar_checker(
                marketing_image=dspy_image,
                ignore_rules=ignore_rules
            )
            grammar_errors = self._convert_grammar_errors(grammar_result.result)
        except Exception as e:
            if verbose:
                print(f"Warning: Grammar check failed: {e}")
            grammar_errors = []

        # Step 3: Check for syntax errors
        if verbose:
            print("Checking syntax...")
        try:
            syntax_result = self.syntax_checker(marketing_image=dspy_image)
            syntax_errors = self._convert_syntax_errors(syntax_result.result)
        except Exception as e:
            if verbose:
                print(f"Warning: Syntax check failed: {e}")
            syntax_errors = []

        # Step 4: Filter out exceptions
        all_errors = spelling_errors + grammar_errors + syntax_errors
        filtered_errors = self.exception_handler.filter_errors(all_errors)

        # Step 5: Generate report
        report = self._generate_report(Path(image_path).name, filtered_errors)

        return report

    def _convert_spelling_errors(self, result: SpellingCheckResult) -> List[ErrorItem]:
        """Convert structured SpellingCheckResult to ErrorItem objects"""
        errors = []
        for error in result.errors:
            errors.append(ErrorItem(
                type="spelling",
                severity="high",
                location="Document",
                found_text=error.word,
                suggestion=error.suggestion,
                context=error.context,
                confidence_score=0.9
            ))
        return errors

    def _convert_grammar_errors(self, result: GrammarCheckResult) -> List[ErrorItem]:
        """Convert structured GrammarCheckResult to ErrorItem objects"""
        errors = []
        for error in result.errors:
            errors.append(ErrorItem(
                type="grammar",
                severity="medium",
                location="Document",
                found_text=error.found_text,
                suggestion=error.suggestion,
                context=error.context,
                confidence_score=0.85
            ))
        return errors

    def _convert_syntax_errors(self, result: SyntaxCheckResult) -> List[ErrorItem]:
        """Convert structured SyntaxCheckResult to ErrorItem objects"""
        errors = []
        for error in result.errors:
            errors.append(ErrorItem(
                type="syntax",
                severity="medium",
                location="Document",
                found_text=error.found_text,
                suggestion=error.suggestion,
                context=error.context,
                confidence_score=0.8
            ))
        return errors

    def _generate_report(self, file_name: str, errors: List[ErrorItem]) -> Dict[str, Any]:
        """Generate final error report"""
        spelling_count = sum(1 for e in errors if e.type == "spelling")
        grammar_count = sum(1 for e in errors if e.type == "grammar")
        syntax_count = sum(1 for e in errors if e.type == "syntax")

        return {
            "file_name": file_name,
            "total_errors": len(errors),
            "error_summary": {
                "spelling_errors": spelling_count,
                "grammar_errors": grammar_count,
                "syntax_errors": syntax_count
            },
            "errors": [
                {
                    "type": e.type,
                    "severity": e.severity,
                    "location": e.location,
                    "found_text": e.found_text,
                    "suggestion": e.suggestion,
                    "context": e.context,
                    "confidence_score": e.confidence_score
                }
                for e in errors
            ]
        }


def check_marketing_material(image_path: str, config_path: str = "config.yaml", verbose: bool = True) -> Dict[str, Any]:
    """
    Main function to check a marketing material image

    Args:
        image_path: Path to the image file
        config_path: Path to configuration file
        verbose: Whether to print progress messages (default: True)

    Returns:
        Error report dictionary
    """
    # Configure DSPy to use Gemini via LiteLLM
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables")

    # Set environment variable for LiteLLM to use
    os.environ["GEMINI_API_KEY"] = api_key

    # Initialize Gemini LM for DSPy using LiteLLM model name format
    # Use gemini-2.0-flash for vision capabilities
    lm = dspy.LM(
        model="gemini/gemini-2.0-flash",
        api_key=api_key,
        temperature=0.1
    )

    dspy.settings.configure(lm=lm)

    # Initialize pipeline
    pipeline = MarketingQAPipeline(config_path)

    # Run quality check
    report = pipeline.forward(image_path, verbose=verbose)

    return report


if __name__ == "__main__":
    # Example usage
    import sys

    # Check for --verbose or -v flag
    verbose = "--verbose" in sys.argv or "-v" in sys.argv
    if verbose:
        sys.argv = [arg for arg in sys.argv if arg not in ["--verbose", "-v"]]

    if len(sys.argv) < 2:
        print("Usage: python marketing_qa.py <image_path> [--verbose]")
        print("\nOptions:")
        print("  --verbose, -v    Show detailed console output")
        print("\nDefault: Only saves to JSON file (quiet mode)")
        sys.exit(1)

    image_path = sys.argv[1]

    if not os.path.exists(image_path):
        print(f"❌ Error: File not found: {image_path}")
        sys.exit(1)

    # Run the check (pass verbose flag)
    report = check_marketing_material(image_path, verbose=verbose)

    # Save report to JSON
    output_file = f"report_{Path(image_path).stem}.json"
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2)

    # Print summary (always shown, even in quiet mode)
    if verbose:
        # Verbose mode - show everything
        print(f"\n{'='*60}")
        print(f"Marketing Material Quality Check - V1")
        print(f"{'='*60}\n")

        print(f"Processing: {image_path}")
        print(f"\n{'='*60}")
        print(f"REPORT: {report['file_name']}")
        print(f"{'='*60}\n")

        print(f"Total Errors Found: {report['total_errors']}")
        print(f"  - Spelling: {report['error_summary']['spelling_errors']}")
        print(f"  - Grammar:  {report['error_summary']['grammar_errors']}")
        print(f"  - Syntax:   {report['error_summary']['syntax_errors']}")
        print()

        if report['total_errors'] > 0:
            print("Detailed Errors:")
            print("-" * 60)
            for i, error in enumerate(report['errors'], 1):
                print(f"\n{i}. [{error['type'].upper()}] {error['severity'].upper()}")
                print(f"   Found: {error['found_text']}")
                print(f"   Suggestion: {error['suggestion']}")
                print(f"   Context: {error['context']}")
                print(f"   Confidence: {error['confidence_score']:.0%}")
        else:
            print("✅ No errors found!")

        print(f"\n{'='*60}\n")
        print(f"Full report saved to: {output_file}")
    else:
        # Quiet mode - just show summary
        status = "✅" if report['total_errors'] == 0 else "❌"
        print(f"{status} {report['file_name']}: {report['total_errors']} errors → {output_file}")
