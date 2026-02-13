"""
Evidence Extraction Engine
Extracts and formats citations from submission text
"""
from typing import List


class EvidenceExtractor:
    """
    Extracts evidence citations from submission text
    """
    
    def extract_citations(
        self, 
        submission_text: str, 
        evidence_snippets: List[str]
    ) -> List[str]:
        """
        Formats evidence snippets as citations
        
        Args:
            submission_text: Full submission text
            evidence_snippets: List of evidence snippets identified by LLM
            
        Returns:
            List of formatted citations
        """
        citations = []
        
        for snippet in evidence_snippets:
            # Clean and format the snippet
            cleaned = snippet.strip()
            if cleaned:
                # Add quotes if not already present
                if not (cleaned.startswith('"') and cleaned.endswith('"')):
                    cleaned = f'"{cleaned}"'
                citations.append(cleaned)
        
        return citations
    
    def validate_evidence(
        self, 
        submission_text: str, 
        citation: str
    ) -> bool:
        """
        Validates that a citation exists in the submission text
        
        Args:
            submission_text: Full submission text
            citation: Citation to validate
            
        Returns:
            True if citation is found in text, False otherwise
        """
        # Remove quotes for matching
        clean_citation = citation.strip('"').strip("'")
        return clean_citation.lower() in submission_text.lower()
