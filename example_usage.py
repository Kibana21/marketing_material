"""
Example usage of the Marketing Materials Quality Checker

HOW TO RUN:
-----------
Option 1: Check your own image (RECOMMENDED)
    python marketing_qa.py path/to/your/image.jpg

Option 2: Run examples
    python example_usage.py

Option 3: Import and use in your code
    from marketing_qa import check_marketing_material
    report = check_marketing_material("brochure.jpg")

IMPORTANT: The main working file is marketing_qa.py
- Uses DSPy + Gemini with structured Pydantic outputs
- No hallucinations (fixed by using dspy.Image.from_file)
- ChainOfThought reasoning for better accuracy
"""

from marketing_qa import check_marketing_material
import json
import os

def example_1_single_file():
    """Example 1: Check a single marketing image"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Single File Check")
    print("="*60)

    # Using the test image we created
    image_path = "material/mdrt.jpg"

    if not os.path.exists(image_path):
        print(f"Error: File not found: {image_path}")
        print("\nAvailable test images:")
        if os.path.exists("material"):
            for f in os.listdir("material"):
                if f.endswith(('.jpg', '.png', '.jpeg')):
                    print(f"  - material/{f}")
        return

    print(f"\nChecking: {image_path}")
    print("-" * 60)

    report = check_marketing_material(image_path)

    # Display results
    print(f"\n📊 RESULTS for: {report['file_name']}")
    print(f"   Total errors: {report['total_errors']}")
    print(f"   - Spelling: {report['error_summary']['spelling_errors']}")
    print(f"   - Grammar:  {report['error_summary']['grammar_errors']}")
    print(f"   - Syntax:   {report['error_summary']['syntax_errors']}")

    if report['total_errors'] > 0:
        print("\n❌ Errors found:")
        for i, error in enumerate(report['errors'], 1):
            print(f"\n{i}. [{error['type'].upper()}] {error['severity']}")
            print(f"   Found:      '{error['found_text']}'")
            print(f"   Suggestion: '{error['suggestion']}'")
            print(f"   Context:    {error['context']}")
            print(f"   Confidence: {error['confidence_score']:.0%}")
    else:
        print("\n✅ No errors found! Document looks good.")

    # Save report
    output_file = f"report_{os.path.splitext(report['file_name'])[0]}.json"
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2)
    print(f"\n💾 Report saved to: {output_file}")


def example_2_batch_processing():
    """Example 2: Batch process multiple files"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Batch Processing")
    print("="*60)

    # Get all images in material folder
    image_files = []
    if os.path.exists("material"):
        image_files = [
            f"material/{f}" for f in os.listdir("material")
            if f.endswith(('.jpg', '.png', '.jpeg'))
        ]

    if not image_files:
        print("\nNo images found in 'material' folder.")
        print("Add some marketing images to material/ folder and try again.")
        return

    print(f"\nFound {len(image_files)} image(s) to process:")
    for img in image_files:
        print(f"  - {img}")

    print("\n" + "-" * 60)

    results = []
    for img_file in image_files:
        try:
            print(f"\n📄 Processing: {img_file}")
            report = check_marketing_material(img_file)

            results.append({
                'file': img_file,
                'errors': report['total_errors'],
                'status': '✅ Clean' if report['total_errors'] == 0 else f"❌ {report['total_errors']} errors"
            })

            print(f"   Status: {results[-1]['status']}")

        except Exception as e:
            print(f"   ❌ Error: {e}")
            results.append({
                'file': img_file,
                'errors': None,
                'status': f"❌ Failed: {str(e)[:50]}"
            })

    # Summary
    print("\n" + "="*60)
    print("BATCH PROCESSING SUMMARY")
    print("="*60)
    for r in results:
        print(f"{r['status']:20} - {r['file']}")


def example_3_with_custom_config():
    """Example 3: Using custom configuration"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Custom Configuration")
    print("="*60)

    print("\n📝 Current configuration: config.yaml")
    print("\nTo customize exception rules:")
    print("  1. Edit config.yaml")
    print("  2. Add your company taglines, entities, or patterns")
    print("  3. Run the checker again")

    print("\nExample config additions:")
    print("""
  company_taglines:
    - "Your Company Slogan Here"

  company_entities:
    - "Your Company Name Ltd"

  dictionary_additions:
    - "customword"
    - "brandname"
    """)


def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║   Marketing Materials Quality Checker - Usage Examples       ║
║   Powered by DSPy + Gemini with Structured Outputs          ║
╚══════════════════════════════════════════════════════════════╝
    """)

    # Run examples
    example_1_single_file()
    example_2_batch_processing()
    example_3_with_custom_config()

    print("\n" + "="*60)
    print("📚 More Information")
    print("="*60)
    print("- README: README_USAGE.md")
    print("- Main script: python marketing_qa.py <image_path>")
    print("- Configuration: config.yaml")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
