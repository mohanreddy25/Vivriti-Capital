import pandas as pd

class FraudAnalyzer:
    """
    Analyzes structured financial data to detect anomalies and potential fraud.
    Focuses on comparing GST (Tax) Returns vs Bank Statements.
    """
    
    def __init__(self, gst_margin_threshold=0.20):
        # Allowable variance between GST Sales and Bank Inflows (e.g. 20%)
        self.gst_margin_threshold = gst_margin_threshold

    def _calculate_total_inflow(self, bank_df):
        """
        Mocks extracting total credit/inflow from a bank statement DataFrame.
        Assumes a column named 'Credit' or 'Deposit' exists.
        """
        # Lowercase columns for easier matching
        columns = [str(c).lower() for c in bank_df.columns]
        
        # Look for a credit column
        credit_col = next((c for c in bank_df.columns if 'credit' in str(c).lower() or 'deposit' in str(c).lower()), None)
        
        if credit_col:
            # Clean stripping commas and spaces if they are strings, then sum
            bank_df[credit_col] = pd.to_numeric(bank_df[credit_col].astype(str).str.replace(',', ''), errors='coerce')
            return float(bank_df[credit_col].sum())
            
        print("Warning: Could not find Credit/Deposit column in Bank Statement.")
        return 0.0

    def _calculate_gst_sales(self, gst_df):
        """
        Mocks extracting total taxable sales from a GST return DataFrame.
        Assumes columns like 'Sales', 'Taxable Value', or 'Total Invoice Value'.
        """
        sales_col = next((c for c in gst_df.columns if 'sale' in str(c).lower() or 'value' in str(c).lower()), None)
        
        if sales_col:
            gst_df[sales_col] = pd.to_numeric(gst_df[sales_col].astype(str).str.replace(',', ''), errors='coerce')
            return float(gst_df[sales_col].sum())
            
        print("Warning: Could not find Sales column in GST Return.")
        return 0.0

    def detect_cashflow_mismatch(self, bank_statement_path, gst_return_path):
        """
        Compares total bank inflows against declared GST sales.
        
        Rules:
        1. If GST Sales >> Bank Inflow: Possible Revenue Inflation.
        2. If Bank Inflow >> GST Sales: Possible unaccounted cash or Circular Trading.
        """
        try:
            # We use pandas directly here, assuming DocumentParser saved these paths
            bank_df = pd.read_csv(bank_statement_path)
            gst_df = pd.read_csv(gst_return_path)
            
            total_inflow = self._calculate_total_inflow(bank_df)
            total_sales = self._calculate_gst_sales(gst_df)
            
            if total_sales == 0:
                variance = float('inf') # Avoid division by zero
            else:
                variance = abs(total_inflow - total_sales) / total_sales
                
            is_flagged = variance > self.gst_margin_threshold
            
            flag_reason = None
            if is_flagged:
                if total_sales > total_inflow:
                    flag_reason = f"High GST Sales ({total_sales}) vs Low Bank Inflow ({total_inflow}): Potential Revenue Inflation."
                else:
                    flag_reason = f"High Bank Inflow ({total_inflow}) vs Low GST Sales ({total_sales}): Potential Circular Trading / Unaccounted Cash."

            return {
                "total_bank_inflow": total_inflow,
                "total_gst_sales": total_sales,
                "variance_percentage": round(variance * 100, 2),
                "fraud_flag": is_flagged,
                "flag_reason": flag_reason
            }
            
        except Exception as e:
            return {"error": f"Failed to compare documents: {e}", "fraud_flag": False}


# Example Usage
if __name__ == "__main__":
    import os
    
    # 1. Create fake data for testing
    os.makedirs("data/raw", exist_ok=True)
    
    bank_data = pd.DataFrame({"Date": ["01-01", "01-02"], "Description": ["Client A", "Client B"], "Credit": [100000, 50000]})
    bank_path = "data/raw/mock_bank.csv"
    bank_data.to_csv(bank_path, index=False)
    
    # Intentionally inflate GST sales to 500,000 to trigger fraud flag
    gst_data = pd.DataFrame({"Invoice": ["INV01", "INV02"], "Taxable Value": [300000, 200000]})
    gst_path = "data/raw/mock_gst.csv"
    gst_data.to_csv(gst_path, index=False)
    
    # 2. Run analysis
    analyzer = FraudAnalyzer(gst_margin_threshold=0.20)
    result = analyzer.detect_cashflow_mismatch(bank_path, gst_path)
    
    import json
    print(json.dumps(result, indent=2))
