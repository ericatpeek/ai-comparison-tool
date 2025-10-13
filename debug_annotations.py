#!/usr/bin/env python3
"""Debug script to specifically check for annotations in OpenAI responses."""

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

# Make a call that should definitely produce citations
print("Making test call to OpenAI Responses API...")
print("Query: 'What are the latest AI news stories this week?'")
print()

response = client.responses.create(
    model="gpt-4o",
    tools=[{"type": "web_search"}],
    input="What are the latest AI news stories this week?"
)

print("\n" + "="*60)
print("ANNOTATION INSPECTION")
print("="*60)

# Check response-level annotations
print(f"\nResponse has 'annotations' attribute: {hasattr(response, 'annotations')}")

# Check output array
if hasattr(response, 'output') and len(response.output) > 0:
    print(f"\nResponse has output array: YES (length: {len(response.output)})")

    output_msg = response.output[0]
    print(f"Output message type: {type(output_msg)}")

    if hasattr(output_msg, 'content'):
        print(f"\nOutput message has 'content': YES (length: {len(output_msg.content)})")

        for idx, content_item in enumerate(output_msg.content):
            print(f"\n--- Content Item {idx} ---")
            print(f"Type: {type(content_item)}")
            print(f"Has 'annotations' attr: {hasattr(content_item, 'annotations')}")

            if hasattr(content_item, 'annotations'):
                print(f"Annotations count: {len(content_item.annotations)}")

                if len(content_item.annotations) > 0:
                    print(f"\n🎯 FOUND ANNOTATIONS!")
                    for ann_idx, annotation in enumerate(content_item.annotations):
                        print(f"\n  Annotation {ann_idx}:")
                        print(f"    Type: {type(annotation)}")
                        print(f"    Attributes: {dir(annotation)}")

                        if hasattr(annotation, 'type'):
                            print(f"    annotation.type: {annotation.type}")
                        if hasattr(annotation, 'url'):
                            print(f"    annotation.url: {annotation.url}")
                        if hasattr(annotation, 'title'):
                            print(f"    annotation.title: {annotation.title}")
                        if hasattr(annotation, 'start_index'):
                            print(f"    annotation.start_index: {annotation.start_index}")
                        if hasattr(annotation, 'end_index'):
                            print(f"    annotation.end_index: {annotation.end_index}")

                        # Full dump
                        if hasattr(annotation, 'model_dump'):
                            print(f"    Full data: {annotation.model_dump()}")
                else:
                    print(f"  ⚠️  Annotations array is EMPTY")

            if hasattr(content_item, 'text'):
                print(f"\nContent text preview: {content_item.text[:200]}...")

print("\n" + "="*60)
print("FULL RESPONSE STRUCTURE (model_dump)")
print("="*60)
print(json.dumps(response.model_dump(), indent=2))
