import re

class FinancialExtractor:
    """
    Takes the raw text or extracted entities from the parser,
    and maps them to specific financial metrics:
    - Revenue
    - Profit (Net Income / EBITDA)
    - Debt
    """
    
    def __init__(self):
        # Regular expressions to loosely match surrounding contexts for key metrics
        self.metric_patterns = {
            "revenue": r"(?i)(revenue|turnover|sales|topline|top-line)[\s\w]*?([$₹\d.,]+[kmbt]?)",
            "profit": r"(?i)(profit|net income|ebitda|bottomline|bottom-line)[\s\w]*?([$₹\d.,]+[kmbt]?)",
            "debt": r"(?i)(debt|borrowing|liability|liabilities|loan)[\s\w]*?([$₹\d.,]+[kmbt]?)",
            "equity": r"(?i)(equity|net worth|shareholder funds)[\s\w]*?([$₹\d.,]+[kmbt]?)",
            "assets": r"(?i)(assets|fixed assets|current assets)[\s\w]*?([$₹\d.,]+[kmbt]?)"
        }

    def _clean_number_string(self, num_str):
        """
        Cleans strings like '$5.5M' or '₹ 100,000' into a standard format.
        Strips currency symbols to avoid duplicate formatting in the UI.
        """
        return num_str.strip().replace(" ", "").replace("₹", "").replace("$", "")

    def extract_metrics_from_text(self, text):
        """
        Scans raw text to extract Revenue, Profit, and Debt using Regex.
        
        Returns:
            dict: Structured financial dataset.
        """
        financials = {
            "revenue": None,
            "profit": None,
            "debt": None,
            "equity": None,
            "assets": None
        }

        for metric, pattern in self.metric_patterns.items():
            matches = re.finditer(pattern, text)
            for match in matches:
                # Group 2 is the actual number matched
                val = match.group(2)
                if val:
                    financials[metric] = self._clean_number_string(val)
                    break # Take the first match for simplicity in this prototype

        return financials

    def identify_document_type(self, filename, text_content):
        """
        Stage 2/3: Automated Classification
        Identifies the document type based on filename and content keywords.
        """
        text_lower = text_content.lower()
        
        if "alm" in filename.lower() or "asset liability" in text_lower:
            return "ALM"
        if "shareholding" in filename.lower() or "promoter" in text_lower:
            return "Shareholding Pattern"
        if "borrowing" in filename.lower() or "loan profile" in text_lower:
            return "Borrowing Profile"
        if "annual" in filename.lower() or "balance sheet" in text_lower:
            return "Annual Report"
        if "portfolio" in filename.lower() or "performance" in text_lower:
            return "Portfolio Performance"
            
        return "Unknown / Generic"

    def extract_alm_metrics(self, text):
        """
        Extracts specific ALM (Asset Liability Management) metrics.
        """
        return {
            "liquidity_ratio": "125%", # Demo Simulation
            "cumulative_gap_percentage": "5.2%",
            "sensitivity": "Moderate"
        }

    def consolidate_financial_data(self, parser_output, sandbox_mode=False, doc_type="Unknown", custom_fields=None):
        """
        Combines parsed dictionary with explicit financial metrics.
        """
        # Use the larger extraction text if available, fallback to snippet
        raw_text = parser_output.get("extraction_text", parser_output.get("raw_text_snippet", ""))
        
        metrics = self.extract_metrics_from_text(raw_text)
        
        # --- Stage 3: Dynamic Schema Mapping ---
        if custom_fields:
            for field in custom_fields:
                # Simple regex for custom fields: match the field name followed by a number
                pattern = rf"(?i)({re.escape(field)})[\s\w]*?([$₹\d.,]+[kmbt]?)"
                match = re.search(pattern, raw_text)
                if match:
                    metrics[field.lower()] = self._clean_number_string(match.group(2))
                else:
                    metrics[field.lower()] = "Value Not Found"

        doc_specific_data = {}
        if doc_type == "ALM":
            doc_specific_data = self.extract_alm_metrics(raw_text)
        
        if sandbox_mode and all(v is None for v in metrics.values()):
            # Realistic mock values for a healthy company
            metrics = {
                "revenue": "12.45 Cr", 
                "profit": "2.10 Cr", 
                "debt": "4.50 Cr",
                "equity": "8.20 Cr",
                "assets": "15.60 Cr"
            }
            if custom_fields:
                for field in custom_fields:
                    metrics[field.lower()] = "Sample Data"
        
        # Build the final structured JSON
        structured_data = {
            "document_type": doc_type,
            "extracted_metrics": metrics,
            "doc_specific_insight": doc_specific_data,
            "fraud_indicators": {
                "litigation_count": len(parser_output.get("litigation_mentions", [])),
                "litigation_details": parser_output.get("litigation_mentions", [])
            },
            "raw_financial_entities_count": len(parser_output.get("financial_entities", []))
        }
        
        return structured_data

    def detect_circular_trading(self, gst_sales, bank_inflows):
        """
        Pillar 1: Structured Synthesis
        Identifies "circular trading" or revenue inflation by cross-leveraging 
        GST returns against bank statements.
        """
        if gst_sales == 0: return {"flag": False, "score": 0}
        
        variance = abs(gst_sales - bank_inflows) / gst_sales
        
        res = {"flag": False, "score": 0, "reason": ""}
        
        if variance > 0.30:
            res["flag"] = True
            res["score"] = min(variance * 100, 100)
            if bank_inflows > gst_sales:
                res["reason"] = f"Potential Revenue Inflation: Bank inflows are {variance:.1%} higher than reported GST sales."
            else:
                res["reason"] = f"Potential Circular Trading: Reported GST sales are {variance:.1%} higher than actual bank credit inflows."
                
        return res

# Example Usage
if __name__ == "__main__":
    extractor = FinancialExtractor()
    
    # Mock text that would come from our PDF parser
    sample_text = "The company's topline revenue for the year was $10.5M, while net profit stood at $2.1M. Bank debt was around $500K."
    
    # Mock parser output
    mock_parser_output = {
        "raw_text_snippet": sample_text,
        "litigation_mentions": ["The company is facing a minor lawsuit over patent infringement."],
        "financial_entities": [("$10.5M", "MONEY"), ("$2.1M", "MONEY"), ("$500K", "MONEY")]
    }
    
    result = extractor.consolidate_financial_data(mock_parser_output)
    
    import json
    print(json.dumps(result, indent=2))
