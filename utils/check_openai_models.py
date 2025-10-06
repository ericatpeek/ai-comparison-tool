import openai
import json

# Load API key
with open('api_keys.json', 'r') as f:
    api_keys = json.load(f)

# Initialize client
client = openai.OpenAI(api_key=api_keys['openai'])

try:
    # List available models
    models = client.models.list()
    
    print("Available OpenAI models for your API key:")
    print("-" * 50)
    
    model_ids = []
    for model in models:
        model_ids.append(model.id)
        print(f"  • {model.id}")
    
    print("-" * 50)
    print(f"Total models available: {len(model_ids)}")
    
    # Check for common models
    common_models = ['gpt-5-mini', 'gpt-5', 'gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo']
    print("\nCommon models availability:")
    for model in common_models:
        if model in model_ids:
            print(f"  ✓ {model} - Available")
        else:
            print(f"  ✗ {model} - Not available")
            
except Exception as e:
    print(f"Error checking models: {e}")