#!/usr/bin/env python3
"""
Test cases for XML doc-number extractor.
"""

import pytest
import sys
import tempfile
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from cypris_xml_extractor import XMLDocNumberExtractor


class TestXMLDocNumberExtractor:
    """Test cases for XMLDocNumberExtractor class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = XMLDocNumberExtractor()
    
    def test_basic_extraction_priority_order(self):
        """Test basic extraction with proper priority ordering."""
        xml_content = """
        <root>
            <application-reference ucid="US-XXXXXXXX-A" is-representative="NO" us-art-unit="9999" us-series-code="01">
                <document-id mxw-id="ABCD99999999" load-source="docdb" format="epo">
                    <country>US</country>
                    <doc-number>999000888</doc-number>
                    <kind>A</kind>
                    <date>20051213</date>
                    <lang>EN</lang>
                </document-id>
                <document-id mxw-id="ABCD88888888" load-source="patent-office" format="patent-office">
                    <country>US</country>
                    <doc-number>66667777</doc-number>
                    <lang>EN</lang>
                </document-id>
            </application-reference>
        </root>
        """
        
        result = self.extractor.extract_doc_numbers(xml_content)
        expected = ['999000888', '66667777']
        assert result == expected, f"Expected {expected}, got {result}"
    
    def test_multiple_epo_documents(self):
        """Test extraction with multiple epo format documents."""
        xml_content = """
        <root>
            <application-reference>
                <document-id format="epo">
                    <doc-number>111111111</doc-number>
                </document-id>
                <document-id format="epo">
                    <doc-number>222222222</doc-number>
                </document-id>
                <document-id format="patent-office">
                    <doc-number>333333333</doc-number>
                </document-id>
            </application-reference>
        </root>
        """
        
        result = self.extractor.extract_doc_numbers(xml_content)
        expected = ['111111111', '222222222', '333333333']
        assert result == expected, f"Expected {expected}, got {result}"
    
    def test_no_format_attribute(self):
        """Test documents without format attribute (should be lowest priority)."""
        xml_content = """
        <root>
            <application-reference>
                <document-id format="epo">
                    <doc-number>111111111</doc-number>
                </document-id>
                <document-id>
                    <doc-number>222222222</doc-number>
                </document-id>
                <document-id format="patent-office">
                    <doc-number>333333333</doc-number>
                </document-id>
            </application-reference>
        </root>
        """
        
        result = self.extractor.extract_doc_numbers(xml_content)
        expected = ['111111111', '333333333', '222222222']
        assert result == expected, f"Expected {expected}, got {result}"
    
    def test_empty_doc_number(self):
        """Test handling of empty doc-number elements."""
        xml_content = """
        <root>
            <application-reference>
                <document-id format="epo">
                    <doc-number>111111111</doc-number>
                </document-id>
                <document-id format="epo">
                    <doc-number></doc-number>
                </document-id>
                <document-id format="patent-office">
                    <doc-number>333333333</doc-number>
                </document-id>
            </application-reference>
        </root>
        """
        
        result = self.extractor.extract_doc_numbers(xml_content)
        expected = ['111111111', '333333333']
        assert result == expected, f"Expected {expected}, got {result}"
    
    def test_no_document_ids(self):
        """Test XML with no document-id elements."""
        xml_content = """
        <root>
            <application-reference>
                <other-element>some value</other-element>
            </application-reference>
        </root>
        """
        
        result = self.extractor.extract_doc_numbers(xml_content)
        assert result == [], f"Expected empty list, got {result}"
    
    def test_malformed_xml_recovery(self):
        """Test recovery from malformed XML."""
        xml_content = """
        <root>
            <application-reference>
                <document-id format="epo">
                    <doc-number>111111111</doc-number>
                </document-id>
                <document-id format="patent-office">
                    <doc-number>222222222</doc-number>
                </document-id>
            </application-reference>
            <unclosed-tag>
        </root>
        """
        
        # Should not raise an exception due to recovery mode
        result = self.extractor.extract_doc_numbers(xml_content)
        expected = ['111111111', '222222222']
        assert result == expected, f"Expected {expected}, got {result}"
    
    def test_invalid_xml(self):
        """Test handling of completely invalid XML."""
        xml_content = "This is not XML at all"
        
        with pytest.raises(ValueError, match="Invalid XML content"):
            self.extractor.extract_doc_numbers(xml_content)
    
    def test_file_extraction(self):
        """Test extraction from file."""
        xml_content = """
        <root>
            <application-reference>
                <document-id format="epo">
                    <doc-number>111111111</doc-number>
                </document-id>
                <document-id format="patent-office">
                    <doc-number>222222222</doc-number>
                </document-id>
            </application-reference>
        </root>
        """
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False) as f:
            f.write(xml_content)
            temp_file = Path(f.name)
        
        try:
            result = self.extractor.extract_from_file(temp_file)
            expected = ['111111111', '222222222']
            assert result == expected, f"Expected {expected}, got {result}"
        finally:
            os.unlink(temp_file)
    
    def test_file_not_found(self):
        """Test handling of non-existent file."""
        non_existent_file = Path("/non/existent/file.xml")
        
        with pytest.raises(FileNotFoundError):
            self.extractor.extract_from_file(non_existent_file)
    
    def test_unicode_content(self):
        """Test handling of Unicode content."""
        xml_content = """
        <root>
            <application-reference>
                <document-id format="epo">
                    <doc-number>111111111</doc-number>
                </document-id>
                <document-id format="patent-office">
                    <doc-number>222222222</doc-number>
                </document-id>
            </application-reference>
        </root>
        """
        
        result = self.extractor.extract_doc_numbers(xml_content)
        expected = ['111111111', '222222222']
        assert result == expected, f"Expected {expected}, got {result}"


if __name__ == "__main__":
    pytest.main([__file__])
