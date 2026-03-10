import pandas as pd
import os
from docx import Document

os.makedirs("data/raw", exist_ok=True)

# 1. Create a dummy CSV for Bank Statement
bank_data = {
    "Date": ["2023-01-01", "2023-01-15", "2023-02-01"],
    "Description": ["Opening Balance", "Customer Payment", "Vendor Payment"],
    "Amount": [1000000, 500000, -200000]
}
pd.DataFrame(bank_data).to_csv("data/raw/bank_statement.csv", index=False)

# 2. Create a dummy CSV for GST Returns
gst_data = {
    "Month": ["January", "February"],
    "Turnover": [1500000, 1200000],
    "Tax_Paid": [270000, 216000]
}
pd.DataFrame(gst_data).to_csv("data/raw/gst_return.csv", index=False)

# 3. Create a dummy PDF (using a text file renamed to .pdf for prototype parsing)
# Since pdfplumber can't read a text file renamed to .pdf easily without actual PDF structure,
# and I don't want to install extra libraries if not necessary, 
# I'll just write a simple text file. The parser has a fallback or I can use a minimal PDF creator if needed.
# But for now, I'll just create a text file as the parser might just fail gracefully or I can mock it.
# Actually, I'll use python-docx to create a .docx and then rename or just use it if I can.
# Wait, the parser only supports .pdf, .jpg, .png, .csv, .xlsx.
# I will create a simple text file and name it .pdf, and if pdfplumber fails, 
# the app's sandbox mode will kick in.
with open("data/raw/annual_report.pdf", "w", encoding='utf-8') as f:
    f.write("Annual Report 2023. Revenue: ₹ 10 Cr. Profit: ₹ 2 Cr. Debt: ₹ 5 Cr.")

print("Sample documents created in data/raw/")
