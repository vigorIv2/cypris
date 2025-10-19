# Cypris XML Doc-Number Extractor

A Python tool for extracting `doc-number` values from patent XML documents with priority ordering based on document format.

## Overview

This tool processes XML documents containing patent data and extracts `doc-number` values in a specific priority order:
1. **EPO format** documents first
2. **Patent-office format** documents second
3. Any other formats last

## Features

- ✅ Priority-based extraction (epo → patent-office → others)
- ✅ Robust XML parsing with error recovery
- ✅ Comprehensive error handling
- ✅ Command-line interface
- ✅ File and stdin input support
- ✅ Verbose logging options
- ✅ Unit tests with pytest
- ✅ Unicode support

## Requirements

- Python 3.8+
- uv (for dependency management)

## Installation

1. **Install uv** (if not already installed):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Clone and setup the project**:
   ```bash
   cd /path/to/Cypris
   uv sync
   ```

## Usage

### Command Line Interface

#### Basic Usage
```bash
# Extract from a file
uv run python xml_extractor.py sample_data.xml

# Extract from stdin
echo '<xml>...</xml>' | uv run python xml_extractor.py

# Verbose output
uv run python xml_extractor.py sample_data.xml --verbose

# Save output to file
uv run python xml_extractor.py sample_data.xml --output results.txt
```

#### Help
```bash
uv run python xml_extractor.py --help
```

### Python API

```python
from xml_extractor import XMLDocNumberExtractor

# Create extractor instance
extractor = XMLDocNumberExtractor()

# Extract from string
xml_content = """
<root>
    <application-reference>
        <document-id format="epo">
            <doc-number>999000888</doc-number>
        </document-id>
        <document-id format="patent-office">
            <doc-number>66667777</doc-number>
        </document-id>
    </application-reference>
</root>
"""

doc_numbers = extractor.extract_doc_numbers(xml_content)
print(doc_numbers)  # ['999000888', '66667777']

# Extract from file
doc_numbers = extractor.extract_from_file(Path("sample_data.xml"))
```

## Testing

Run the test suite:

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=xml_extractor

# Run specific test file
uv run pytest tests/test_xml_extractor.py

# Run with verbose output
uv run pytest -v
```

## Example Output

Given the sample XML file (`sample_data.xml`):

```bash
uv run python xml_extractor.py sample_data.xml
```

**Expected Output:**
```
999000888
55554444
11110000
66667777
33332222
99998888
```

The output shows doc-numbers in priority order:
1. EPO format documents: `999000888`, `55554444`, `11110000`
2. Patent-office format documents: `66667777`, `33332222`, `99998888`

## XML Structure Assumptions

The tool makes the following assumptions about the XML structure:

1. **Document Structure**: XML contains `application-reference` elements with `document-id` children
2. **Format Attribute**: `document-id` elements have a `format` attribute that can be:
   - `"epo"` (highest priority)
   - `"patent-office"` (second priority)
   - Any other value or missing (lowest priority)
3. **Doc-Number Element**: `document-id` elements contain a `doc-number` child element with text content
4. **XML Validity**: The XML is well-formed or can be parsed with lxml's recovery mechanisms
5. **Encoding**: XML content is UTF-8 encoded

## Error Handling

The tool handles various error conditions gracefully:

- **Malformed XML**: Uses lxml's recovery mode to parse partially broken XML
- **Missing Files**: Clear error messages for non-existent files
- **Encoding Issues**: Handles Unicode decode errors
- **Empty Content**: Skips empty or whitespace-only doc-number values
- **Missing Elements**: Logs warnings for missing document-id or doc-number elements

## Project Structure

```
Cypris/
├── xml_extractor.py          # Main extraction module
├── pyproject.toml            # Project configuration and dependencies
├── sample_data.xml           # Sample XML data for testing
├── tests/
│   └── test_xml_extractor.py # Unit tests
├── README.md                 # This file
└── request.txt               # Original requirements
```

## Dependencies

- **lxml**: XML parsing and processing
- **pytest**: Testing framework (dev dependency)
- **pytest-cov**: Coverage reporting (dev dependency)

## Development

### Adding New Features

1. Create a feature branch
2. Add tests for new functionality
3. Implement the feature
4. Run tests: `uv run pytest`
5. Update documentation

### Code Style

The code follows Python best practices:
- Type hints for better code documentation
- Comprehensive error handling
- Detailed logging
- Clear docstrings
- Unit tests for all functionality

## License

This project is part of the Cypris Data Engineer Challenge.

## Support

For questions or issues, please refer to the test cases in `tests/test_xml_extractor.py` for usage examples.
