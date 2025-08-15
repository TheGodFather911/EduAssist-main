import requests
import sys
import os

def test_gemini_api_key(api_key):
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={api_key}"

    headers = {
        "Content-Type": "application/json"
    }

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": "Hello, Gemini!"}
                ]
            }
        ]
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, str(e)

def list_models(api_key):
    print("🔎 Checking available models for this key...")
    url = f"https://generativelanguage.googleapis.com/v1/models?key={api_key}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            models = response.json().get("models", [])
            if not models:
                print("⚠️ No models available for this API key.")
            else:
                print("📜 Models available:")
                for model in models:
                    print(f" - {model['name']} (methods: {model.get('supportedGenerationMethods')})")
        else:
            print("❌ Failed to list models:", response.status_code)
            print(response.json())
    except Exception as e:
        print("❌ Error calling listModels:", str(e))

def test_single_key(key):
    print(f"🔍 Testing key: {key[:8]}...")
    valid, details = test_gemini_api_key(key)
    if valid:
        print("✅ VALID")
    else:
        print("❌ INVALID")
        if isinstance(details, dict):
            message = details.get("error", {}).get("message", "Unknown error")
            print("   → Reason:", message)
            if "models/gemini-1.5-pro is not found" in message:
                list_models(key)
        else:
            print("   → Error:", details)

def test_keys_from_file(filename):
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return

    with open(filename, "r") as file:
        keys = [line.strip() for line in file if line.strip()]

    print(f"\n🔍 Testing {len(keys)} API keys from '{filename}'...\n")
    for i, key in enumerate(keys, start=1):
        print(f"[{i}] Key: {key[:8]}... ", end="")
        valid, details = test_gemini_api_key(key)
        if valid:
            print("✅ VALID")
        else:
            print("❌ INVALID")
            if isinstance(details, dict):
                message = details.get("error", {}).get("message", "Unknown error")
                print("   → Reason:", message)
                if "models/gemini-pro is not found" in message:
                    list_models(key)
            else:
                print("   → Error:", details)

def print_usage():
    print("Usage:")
    print("  python gemini_key_tester.py YOUR_API_KEY")
    print("  python gemini_key_tester.py --file keys.txt")

if __name__ == "__main__":
    if len(sys.argv) == 2:
        test_single_key(sys.argv[1])
    elif len(sys.argv) == 3 and sys.argv[1] == "--file":
        test_keys_from_file(sys.argv[2])
    else:
        print_usage()
