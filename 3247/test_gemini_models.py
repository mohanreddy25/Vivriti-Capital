import google.generativeai as genai

api_key = "AIzaSyCUUEhltxvElPotP9ISgDfQLRv13MFrmO8"
genai.configure(api_key=api_key)

try:
    print("Listing available models...")
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"Model: {m.name}, DisplayName: {m.display_name}")
except Exception as e:
    print(f"Error: {e}")
