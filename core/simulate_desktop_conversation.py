#!/usr/bin/env python3
"""
Desktop Conversation Simulator with Web Search

This script simulates ChatGPT desktop app conversations using OpenAI's Responses API
with built-in web search capabilities. It provides:
- Multi-turn conversations with server-side state management
- Automatic web search integration
- Citation extraction and display
- Conversation history tracking

Usage:
    python simulate_desktop_conversation.py --prompt "What's the latest news on AI?"
    python simulate_desktop_conversation.py --interactive
    python simulate_desktop_conversation.py --conversation-id session_123 --prompt "Continue our discussion"
"""

import os
import sys
import json
import argparse
from datetime import datetime
from typing import Optional, List, Dict, Any

try:
    from openai import OpenAI
except ImportError:
    print("Error: openai package not installed. Run: pip install openai")
    sys.exit(1)


class DesktopConversationSimulator:
    """Simulates ChatGPT desktop conversations with web search."""

    def __init__(self, api_key: str, model: str = "gpt-4o"):
        """
        Initialize the conversation simulator.

        Args:
            api_key: OpenAI API key
            model: Model to use (gpt-4o, gpt-5, etc.)
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.conversation_history = []

    def send_message(
        self,
        message: str,
        state_id: Optional[str] = None,
        enable_web_search: bool = True,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Send a message and get a response with optional web search.

        Args:
            message: User message/query
            state_id: Optional conversation state ID for multi-turn conversations
            enable_web_search: Whether to enable web search tool
            verbose: Whether to print detailed output

        Returns:
            Dictionary containing response, citations, and metadata
        """
        if verbose:
            print(f"\n{'='*60}")
            print(f"User: {message}")
            print(f"{'='*60}")

        # Build tools array
        tools = []
        if enable_web_search:
            tools.append({"type": "web_search"})

        # Prepare API call parameters
        params = {
            "model": self.model,
            "input": message,
        }

        if tools:
            params["tools"] = tools

        if state_id:
            params["state_id"] = state_id

        try:
            # Call Responses API
            if verbose:
                print("\nCalling OpenAI Responses API...")
                if enable_web_search:
                    print("  - Web search: ENABLED")
                if state_id:
                    print(f"  - Conversation state: {state_id}")

            response = self.client.responses.create(**params)

            # Extract response text
            output_text = response.output_text if hasattr(response, 'output_text') else str(response)

            # Extract citations
            citations = []
            if hasattr(response, 'annotations'):
                for annotation in response.annotations:
                    if hasattr(annotation, 'type') and annotation.type == 'url_citation':
                        citations.append({
                            'url': getattr(annotation, 'url', None),
                            'title': getattr(annotation, 'title', None),
                            'location': getattr(annotation, 'location', None)
                        })

            # Build result
            result = {
                'message': message,
                'response': output_text,
                'citations': citations,
                'state_id': state_id,
                'model': self.model,
                'timestamp': datetime.now().isoformat(),
                'success': True,
                'error': None
            }

            # Store in history
            self.conversation_history.append(result)

            # Display response
            if verbose:
                print(f"\nAssistant ({self.model}):")
                print(f"{output_text}")

                if citations:
                    print(f"\n📚 Sources ({len(citations)}):")
                    for i, citation in enumerate(citations, 1):
                        print(f"  [{i}] {citation['title']}")
                        print(f"      {citation['url']}")

            return result

        except Exception as e:
            error_result = {
                'message': message,
                'response': None,
                'citations': [],
                'state_id': state_id,
                'model': self.model,
                'timestamp': datetime.now().isoformat(),
                'success': False,
                'error': str(e)
            }

            if verbose:
                print(f"\n❌ Error: {e}")

            self.conversation_history.append(error_result)
            return error_result

    def interactive_mode(self, state_id: Optional[str] = None):
        """
        Start an interactive conversation session.

        Args:
            state_id: Optional conversation state ID to continue previous conversation
        """
        print("\n" + "="*60)
        print("ChatGPT Desktop Conversation Simulator")
        print("="*60)
        print(f"Model: {self.model}")
        print("Web Search: ENABLED")
        if state_id:
            print(f"Conversation ID: {state_id}")
        else:
            state_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            print(f"New Conversation ID: {state_id}")
        print("\nCommands:")
        print("  - Type your message and press Enter")
        print("  - Type 'quit' or 'exit' to end conversation")
        print("  - Type 'history' to see conversation history")
        print("  - Type 'save' to save conversation to JSON")
        print("="*60)

        while True:
            try:
                user_input = input("\nYou: ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ['quit', 'exit']:
                    print("\nEnding conversation. Goodbye!")
                    break

                if user_input.lower() == 'history':
                    self.print_history()
                    continue

                if user_input.lower() == 'save':
                    filename = self.save_conversation(state_id)
                    print(f"\n✓ Conversation saved to: {filename}")
                    continue

                # Send message
                self.send_message(
                    message=user_input,
                    state_id=state_id,
                    enable_web_search=True,
                    verbose=True
                )

            except KeyboardInterrupt:
                print("\n\nConversation interrupted. Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")

    def print_history(self):
        """Print conversation history."""
        if not self.conversation_history:
            print("\nNo conversation history yet.")
            return

        print("\n" + "="*60)
        print("CONVERSATION HISTORY")
        print("="*60)

        for i, turn in enumerate(self.conversation_history, 1):
            print(f"\n[{i}] {turn['timestamp']}")
            print(f"User: {turn['message']}")
            if turn['success']:
                print(f"Assistant: {turn['response'][:200]}...")
                if turn['citations']:
                    print(f"Citations: {len(turn['citations'])} sources")
            else:
                print(f"Error: {turn['error']}")

    def save_conversation(self, filename_prefix: Optional[str] = None) -> str:
        """
        Save conversation history to JSON file.

        Args:
            filename_prefix: Optional prefix for filename

        Returns:
            Path to saved file
        """
        if filename_prefix:
            filename = f"{filename_prefix}_conversation.json"
        else:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"conversation_{timestamp}.json"

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump({
                'model': self.model,
                'conversation': self.conversation_history,
                'saved_at': datetime.now().isoformat()
            }, f, indent=2, ensure_ascii=False)

        return filename


def load_api_key(config_file: str = 'api_keys.json') -> str:
    """
    Load OpenAI API key from config file or environment.

    Args:
        config_file: Path to API keys configuration file

    Returns:
        OpenAI API key
    """
    from utils.file_utils import load_api_keys

    api_keys = load_api_keys(config_file)

    if api_keys.get('openai'):
        return api_keys['openai']

    # No key found
    raise ValueError(
        "OpenAI API key not found. Please either:\n"
        "  1. Create api_keys.json with {'openai': 'your-key'}\n"
        "  2. Set OPENAI_API_KEY environment variable"
    )


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Simulate ChatGPT desktop conversations with web search',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single query with web search
  python simulate_desktop_conversation.py --prompt "What's the latest AI news?"

  # Interactive conversation mode
  python simulate_desktop_conversation.py --interactive

  # Continue previous conversation
  python simulate_desktop_conversation.py --interactive --conversation-id session_123

  # Use specific model
  python simulate_desktop_conversation.py --interactive --model gpt-5

  # Save conversation to specific file
  python simulate_desktop_conversation.py --interactive --save-as my_conversation
        """
    )

    parser.add_argument(
        '--prompt',
        type=str,
        help='Single message to send (non-interactive mode)'
    )

    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Start interactive conversation mode'
    )

    parser.add_argument(
        '--conversation-id',
        type=str,
        help='Conversation state ID to continue previous conversation'
    )

    parser.add_argument(
        '--model',
        type=str,
        default='gpt-4o',
        help='OpenAI model to use (default: gpt-4o)'
    )

    parser.add_argument(
        '--no-web-search',
        action='store_true',
        help='Disable web search tool'
    )

    parser.add_argument(
        '--config',
        type=str,
        default='api_keys.json',
        help='API keys configuration file (default: api_keys.json)'
    )

    parser.add_argument(
        '--save-as',
        type=str,
        help='Save conversation with specific filename prefix'
    )

    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Minimize output'
    )

    args = parser.parse_args()

    # Load API key
    try:
        api_key = load_api_key(args.config)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    # Initialize simulator
    simulator = DesktopConversationSimulator(
        api_key=api_key,
        model=args.model
    )

    # Interactive mode
    if args.interactive:
        simulator.interactive_mode(state_id=args.conversation_id)

        # Save if requested
        if args.save_as:
            filename = simulator.save_conversation(args.save_as)
            print(f"\n✓ Conversation saved to: {filename}")

    # Single prompt mode
    elif args.prompt:
        result = simulator.send_message(
            message=args.prompt,
            state_id=args.conversation_id,
            enable_web_search=not args.no_web_search,
            verbose=not args.quiet
        )

        # Save if requested
        if args.save_as:
            filename = simulator.save_conversation(args.save_as)
            if not args.quiet:
                print(f"\n✓ Conversation saved to: {filename}")

        # Exit with appropriate code
        sys.exit(0 if result['success'] else 1)

    # No mode specified
    else:
        parser.print_help()
        print("\nError: Please specify either --prompt or --interactive mode")
        sys.exit(1)


if __name__ == "__main__":
    main()
