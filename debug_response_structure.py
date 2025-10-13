#!/usr/bin/env python3
"""Debug script to inspect OpenAI Responses API response structure."""

import os
import json
from openai import OpenAI

# Load API key
api_key = os.environ.get('OPENAI_API_KEY')
if not api_key:
    try:
        with open('api_keys.json') as f:
            keys = json.load(f)
            api_key = keys.get('openai')
    except:
        pass

if not api_key:
    print("Error: No OpenAI API key found")
    exit(1)

client = OpenAI(api_key=api_key)

# Make a simple test call
print("Making test call to OpenAI Responses API...")
response = client.responses.create(
    model="gpt-4o",
    tools=[{"type": "web_search"}],
    input="What are the top 3 apartment neighborhoods in Atlanta?"
)

print("\n" + "="*60)
print("RESPONSE OBJECT STRUCTURE")
print("="*60)

# Inspect response object
print(f"\nResponse type: {type(response)}")
print(f"\nResponse attributes: {dir(response)}")

# Check for output_text
if hasattr(response, 'output_text'):
    print(f"\nHas output_text: YES")
    print(f"Output text preview: {response.output_text[:200]}...")
else:
    print(f"\nHas output_text: NO")

# Check for annotations
if hasattr(response, 'annotations'):
    print(f"\nHas annotations: YES")
    print(f"Annotations type: {type(response.annotations)}")
    print(f"Number of annotations: {len(response.annotations)}")

    if len(response.annotations) > 0:
        print(f"\nFirst annotation:")
        annotation = response.annotations[0]
        print(f"  Type: {type(annotation)}")
        print(f"  Attributes: {dir(annotation)}")

        if hasattr(annotation, 'type'):
            print(f"  annotation.type: {annotation.type}")
        if hasattr(annotation, 'url'):
            print(f"  annotation.url: {annotation.url}")
        if hasattr(annotation, 'title'):
            print(f"  annotation.title: {annotation.title}")
else:
    print(f"\nHas annotations: NO")

# Check for output array
if hasattr(response, 'output'):
    print(f"\nHas output: YES")
    print(f"Output type: {type(response.output)}")
    if isinstance(response.output, list):
        print(f"Output length: {len(response.output)}")
        if len(response.output) > 0:
            print(f"First output item type: {type(response.output[0])}")
            print(f"First output item attributes: {dir(response.output[0])}")
else:
    print(f"\nHas output: NO")

# Raw dump
print("\n" + "="*60)
print("RAW RESPONSE")
print("="*60)
print(response)

print("\n" + "="*60)
print("RESPONSE MODEL DUMP (if available)")
print("="*60)
if hasattr(response, 'model_dump'):
    print(json.dumps(response.model_dump(), indent=2))
elif hasattr(response, 'dict'):
    print(json.dumps(response.dict(), indent=2))
else:
    print("No structured dump available")
