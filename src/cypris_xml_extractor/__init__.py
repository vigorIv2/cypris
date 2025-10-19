#!/usr/bin/env python3
"""
XML Attribute Extraction Tool for Patent Documents

This module extracts doc-number values from XML documents containing patent data,
prioritizing 'epo' format over 'patent-office' format as specified in the requirements.
"""

import sys
import argparse
from typing import List, Tuple, Optional
from pathlib import Path
import logging
from lxml import etree

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class XMLDocNumberExtractor:
    """
    Extracts doc-number values from patent XML documents with priority ordering.
    
    Assumptions about XML structure:
    1. The XML contains application-reference elements with document-id children
    2. document-id elements have a 'format' attribute that can be 'epo' or 'patent-office'
    3. document-id elements contain a doc-number child element with text content
    4. The XML is well-formed or can be parsed with lxml's recovery mechanisms
    5. Missing format attributes are treated as lowest priority
    """
    
    def __init__(self):
        self.priority_order = ['epo', 'patent-office']
    
    def extract_doc_numbers(self, xml_content: str) -> List[str]:
        """
        Extract doc-number values from XML content in priority order.
        
        Args:
            xml_content: Raw XML content as string
            
        Returns:
            List of doc-number values in priority order (epo first, then patent-office)
            
        Raises:
            ValueError: If XML content cannot be parsed
        """
        try:
            # Parse XML with recovery for malformed content
            parser = etree.XMLParser(recover=True)
            root = etree.fromstring(xml_content.encode('utf-8'), parser)
            
            # Check if parsing was successful
            if root is None:
                raise ValueError("XML parsing failed - no root element found")
            
            # Find all document-id elements
            doc_ids = root.xpath('.//document-id')
            
            if not doc_ids:
                logger.warning("No document-id elements found in XML")
                return []
            
            # Group doc-numbers by format priority
            doc_numbers_by_format = {}
            
            for doc_id in doc_ids:
                format_attr = doc_id.get('format', 'unknown')
                doc_number_elem = doc_id.find('doc-number')
                
                if doc_number_elem is not None and doc_number_elem.text:
                    doc_number = doc_number_elem.text.strip()
                    if doc_number:  # Only add non-empty doc numbers
                        if format_attr not in doc_numbers_by_format:
                            doc_numbers_by_format[format_attr] = []
                        doc_numbers_by_format[format_attr].append(doc_number)
                        logger.debug(f"Found doc-number '{doc_number}' with format '{format_attr}'")
                else:
                    logger.warning("Found document-id without doc-number or empty doc-number")
            
            # Sort by priority order
            result = []
            for format_type in self.priority_order:
                if format_type in doc_numbers_by_format:
                    result.extend(doc_numbers_by_format[format_type])
                    logger.info(f"Added {len(doc_numbers_by_format[format_type])} doc-numbers from format '{format_type}'")
            
            # Add any remaining formats not in priority list
            for format_type, doc_numbers in doc_numbers_by_format.items():
                if format_type not in self.priority_order:
                    result.extend(doc_numbers)
                    logger.info(f"Added {len(doc_numbers)} doc-numbers from unknown format '{format_type}'")
            
            return result
            
        except etree.XMLSyntaxError as e:
            logger.error(f"XML syntax error: {e}")
            raise ValueError(f"Invalid XML content: {e}")
        except Exception as e:
            logger.error(f"Unexpected error parsing XML: {e}")
            raise ValueError(f"Error processing XML: {e}")
    
    def extract_from_file(self, file_path: Path) -> List[str]:
        """
        Extract doc-numbers from an XML file.
        
        Args:
            file_path: Path to the XML file
            
        Returns:
            List of doc-number values in priority order
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file cannot be read or parsed
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return self.extract_doc_numbers(content)
        except FileNotFoundError:
            logger.error(f"File not found: {file_path}")
            raise
        except UnicodeDecodeError as e:
            logger.error(f"File encoding error: {e}")
            raise ValueError(f"Cannot decode file {file_path}: {e}")
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            raise ValueError(f"Error reading file {file_path}: {e}")


def main():
    """Main entry point for command-line usage."""
    parser = argparse.ArgumentParser(
        description="Extract doc-number values from patent XML documents",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python xml_extractor.py input.xml
  python xml_extractor.py input.xml --verbose
  echo '<xml>...</xml>' | python xml_extractor.py
        """
    )
    
    parser.add_argument(
        'input',
        nargs='?',
        help='Path to XML file (if not provided, reads from stdin)'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    parser.add_argument(
        '--output', '-o',
        help='Output file path (if not provided, prints to stdout)'
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        extractor = XMLDocNumberExtractor()
        
        if args.input:
            # Read from file
            file_path = Path(args.input)
            doc_numbers = extractor.extract_from_file(file_path)
        else:
            # Read from stdin
            xml_content = sys.stdin.read()
            doc_numbers = extractor.extract_doc_numbers(xml_content)
        
        # Output results
        output_content = '\n'.join(doc_numbers)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output_content)
            logger.info(f"Results written to {args.output}")
        else:
            print(output_content)
            
        logger.info(f"Successfully extracted {len(doc_numbers)} doc-numbers")
        
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
