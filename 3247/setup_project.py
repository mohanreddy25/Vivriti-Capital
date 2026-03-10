import os

def create_project_structure(base_path="."):
    """
    Creates the foundational directory structure and boilerplate files
    for the AI Credit Decisioning Engine prototype.
    """
    folders = [
        "data/raw",
        "data/processed",
        "data/output",
        "src/ingestion",
        "src/analysis",
        "src/research",
        "src/scoring",
        "src/recommendation",
        "src/reporting",
        "src/utils"
    ]
    
    files = {
        "src/__init__.py": "",
        "src/ingestion/__init__.py": "",
        "src/analysis/__init__.py": "",
        "src/research/__init__.py": "",
        "src/scoring/__init__.py": "",
        "src/recommendation/__init__.py": "",
        "src/reporting/__init__.py": "",
        "src/utils/__init__.py": "",
        "app.py": "# Streamlit Dashboard Entry Point\nimport streamlit as st\n\nst.set_page_config(page_title='Credit Decisioning Engine', layout='wide')\nst.title('AI Credit Decisioning Engine')\nst.write('Welcome to the Credit Analyst Prototype!')\n",
        "requirements.txt": (
            "pdfplumber\n"
            "pytesseract\n"
            "spacy\n"
            "beautifulsoup4\n"
            "requests\n"
            "pandas\n"
            "numpy\n"
            "scikit-learn\n"
            "python-docx\n"
            "streamlit\n"
        )
    }

    print("Checking and creating project directories...")
    for folder in folders:
        folder_path = os.path.join(base_path, folder)
        os.makedirs(folder_path, exist_ok=True)
        print(f"Created directory: {folder_path}")
        
    print("\nCreating initial project files...")
    for filepath, content in files.items():
        full_filepath = os.path.join(base_path, filepath)
        if not os.path.exists(full_filepath):
            with open(full_filepath, "w") as f:
                f.write(content)
            print(f"Created file: {full_filepath}")

    print("\nProject architecture successfully initialized!")

if __name__ == "__main__":
    create_project_structure()
