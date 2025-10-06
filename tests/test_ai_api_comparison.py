#!/usr/bin/env python3
"""
Comprehensive test suite for ai_api_comparison.py

This test suite covers:
1. Unit tests for individual API functions
2. Integration tests with mocked API calls
3. File I/O operations
4. Command-line argument parsing
5. Error handling scenarios for multiple APIs
"""

import unittest
import unittest.mock as mock
import os
import csv
import tempfile
import json
import sys
from io import StringIO

# Import the module we're testing
try:
    import ai_api_comparison
    AI_COMPARISON_AVAILABLE = True
except ImportError as e:
    AI_COMPARISON_AVAILABLE = False
    AI_COMPARISON_IMPORT_ERROR = str(e)


class TestAIAPIComparison(unittest.TestCase):
    """Test cases for ai_api_comparison.py functions"""

    def setUp(self):
        """Set up test fixtures before each test method."""
        if not AI_COMPARISON_AVAILABLE:
            self.skipTest(f"ai_api_comparison module not available: {AI_COMPARISON_IMPORT_ERROR}")

        self.test_prompt = "Explain quantum computing"
        self.test_api_keys = {
            "openai": "test-openai-key",
            "perplexity": "test-perplexity-key",
            "gemini": "test-gemini-key",
            "anthropic": "test-anthropic-key"
        }
        self.mock_responses = {
            "openai": "OpenAI response about quantum computing",
            "perplexity": "Perplexity response about quantum computing",
            "gemini": "Gemini response about quantum computing",
            "anthropic": "Anthropic response about quantum computing"
        }

    def test_call_openai_api_success(self):
        """Test successful OpenAI API call"""
        with mock.patch('openai.OpenAI') as mock_openai:
            # Mock the OpenAI client and response
            mock_client = mock.Mock()
            mock_openai.return_value = mock_client
            
            mock_response = mock.Mock()
            mock_response.choices = [mock.Mock()]
            mock_response.choices[0].message.content = self.mock_responses["openai"]
            mock_client.chat.completions.create.return_value = mock_response
            
            # Call the function
            result = ai_api_comparison.call_openai_api(self.test_prompt, self.test_api_keys["openai"])
            
            # Assertions
            self.assertEqual(result, self.mock_responses["openai"])
            mock_openai.assert_called_once_with(api_key=self.test_api_keys["openai"])

    def test_call_openai_api_error(self):
        """Test OpenAI API call with error"""
        with mock.patch('openai.OpenAI') as mock_openai:
            mock_openai.side_effect = Exception("OpenAI connection failed")
            
            result = ai_api_comparison.call_openai_api(self.test_prompt, self.test_api_keys["openai"])
            
            self.assertTrue(result.startswith("OpenAI API Error:"))
            self.assertIn("OpenAI connection failed", result)

    def test_call_perplexity_api_success(self):
        """Test successful Perplexity API call"""
        mock_response_data = {
            "choices": [{"message": {"content": self.mock_responses["perplexity"]}}]
        }
        
        with mock.patch('requests.post') as mock_post:
            mock_response = mock.Mock()
            mock_response.json.return_value = mock_response_data
            mock_post.return_value = mock_response
            
            result = ai_api_comparison.call_perplexity_api(self.test_prompt, self.test_api_keys["perplexity"])
            
            self.assertEqual(result, self.mock_responses["perplexity"])
            mock_post.assert_called_once()

    def test_call_perplexity_api_error(self):
        """Test Perplexity API call with error"""
        with mock.patch('requests.post') as mock_post:
            mock_post.side_effect = Exception("Perplexity connection failed")
            
            result = ai_api_comparison.call_perplexity_api(self.test_prompt, self.test_api_keys["perplexity"])
            
            self.assertTrue(result.startswith("Perplexity API Error:"))

    def test_call_gemini_api_success(self):
        """Test successful Gemini API call"""
        if not hasattr(ai_api_comparison, 'GEMINI_AVAILABLE') or not ai_api_comparison.GEMINI_AVAILABLE:
            # Test the error case when Gemini is not available
            result = ai_api_comparison.call_gemini_api(self.test_prompt, self.test_api_keys["gemini"])
            self.assertTrue(result.startswith("Gemini API Error:"))
            self.assertIn("not installed", result)
            return

        with mock.patch('google.generativeai.configure') as mock_configure:
            with mock.patch('google.generativeai.GenerativeModel') as mock_model_class:
                mock_model = mock.Mock()
                mock_model_class.return_value = mock_model

                mock_response = mock.Mock()
                mock_response.text = self.mock_responses["gemini"]
                mock_model.generate_content.return_value = mock_response

                result = ai_api_comparison.call_gemini_api(self.test_prompt, self.test_api_keys["gemini"])

                self.assertEqual(result, self.mock_responses["gemini"])
                mock_configure.assert_called_once_with(api_key=self.test_api_keys["gemini"])

    def test_call_gemini_api_error(self):
        """Test Gemini API call with error"""
        if not hasattr(ai_api_comparison, 'GEMINI_AVAILABLE') or not ai_api_comparison.GEMINI_AVAILABLE:
            # Test the error case when Gemini is not available
            result = ai_api_comparison.call_gemini_api(self.test_prompt, self.test_api_keys["gemini"])
            self.assertTrue(result.startswith("Gemini API Error:"))
            return

        with mock.patch('google.generativeai.configure') as mock_configure:
            mock_configure.side_effect = Exception("Gemini connection failed")

            result = ai_api_comparison.call_gemini_api(self.test_prompt, self.test_api_keys["gemini"])

            self.assertTrue(result.startswith("Gemini API Error:"))

    def test_call_anthropic_api_success(self):
        """Test successful Anthropic API call"""
        if not hasattr(ai_api_comparison, 'ANTHROPIC_AVAILABLE') or not ai_api_comparison.ANTHROPIC_AVAILABLE:
            # Test the error case when Anthropic is not available
            result = ai_api_comparison.call_anthropic_api(self.test_prompt, self.test_api_keys["anthropic"])
            self.assertTrue(result.startswith("Anthropic API Error:"))
            self.assertIn("not installed", result)
            return

        with mock.patch('anthropic.Anthropic') as mock_anthropic:
            mock_client = mock.Mock()
            mock_anthropic.return_value = mock_client

            mock_message = mock.Mock()
            mock_message.content = [mock.Mock()]
            mock_message.content[0].text = self.mock_responses["anthropic"]
            mock_client.messages.create.return_value = mock_message

            result = ai_api_comparison.call_anthropic_api(self.test_prompt, self.test_api_keys["anthropic"])

            self.assertEqual(result, self.mock_responses["anthropic"])
            mock_anthropic.assert_called_once_with(api_key=self.test_api_keys["anthropic"])

    def test_call_anthropic_api_error(self):
        """Test Anthropic API call with error"""
        if not hasattr(ai_api_comparison, 'ANTHROPIC_AVAILABLE') or not ai_api_comparison.ANTHROPIC_AVAILABLE:
            # Test the error case when Anthropic is not available
            result = ai_api_comparison.call_anthropic_api(self.test_prompt, self.test_api_keys["anthropic"])
            self.assertTrue(result.startswith("Anthropic API Error:"))
            return

        with mock.patch('anthropic.Anthropic') as mock_anthropic:
            mock_anthropic.side_effect = Exception("Anthropic connection failed")

            result = ai_api_comparison.call_anthropic_api(self.test_prompt, self.test_api_keys["anthropic"])

            self.assertTrue(result.startswith("Anthropic API Error:"))

    def test_save_to_csv_all_responses(self):
        """Test saving all API responses to CSV"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as temp_file:
            temp_filename = temp_file.name
        
        try:
            # Remove the file so we can test creating a new one
            os.unlink(temp_filename)
            
            # Save to CSV
            ai_api_comparison.save_to_csv(self.test_prompt, self.mock_responses, temp_filename)
            
            # Verify file was created and has correct content
            self.assertTrue(os.path.exists(temp_filename))
            
            with open(temp_filename, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                rows = list(reader)
                
                self.assertEqual(len(rows), 1)
                row = rows[0]
                self.assertEqual(row['prompt'], self.test_prompt)
                self.assertEqual(row['openai_response'], self.mock_responses['openai'])
                self.assertEqual(row['perplexity_response'], self.mock_responses['perplexity'])
                self.assertEqual(row['gemini_response'], self.mock_responses['gemini'])
                self.assertEqual(row['anthropic_response'], self.mock_responses['anthropic'])
                self.assertIn('timestamp', row)
                
        finally:
            # Clean up
            if os.path.exists(temp_filename):
                os.unlink(temp_filename)

    def test_save_to_csv_partial_responses(self):
        """Test saving partial API responses to CSV (some APIs failed)"""
        partial_responses = {
            "openai": "OpenAI worked",
            "gemini": "Gemini worked"
            # perplexity and anthropic missing (simulating API failures)
        }
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as temp_file:
            temp_filename = temp_file.name
        
        try:
            os.unlink(temp_filename)
            
            ai_api_comparison.save_to_csv(self.test_prompt, partial_responses, temp_filename)
            
            with open(temp_filename, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                rows = list(reader)
                
                self.assertEqual(len(rows), 1)
                row = rows[0]
                self.assertEqual(row['openai_response'], "OpenAI worked")
                self.assertEqual(row['gemini_response'], "Gemini worked")
                self.assertEqual(row['perplexity_response'], "N/A")
                self.assertEqual(row['anthropic_response'], "N/A")
                
        finally:
            if os.path.exists(temp_filename):
                os.unlink(temp_filename)


class TestAIAPIComparisonIntegration(unittest.TestCase):
    """Integration tests for the complete workflow"""

    def setUp(self):
        """Set up test fixtures"""
        if not AI_COMPARISON_AVAILABLE:
            self.skipTest(f"ai_api_comparison module not available: {AI_COMPARISON_IMPORT_ERROR}")

        self.test_config = {
            "openai": "test-openai-key",
            "perplexity": "test-perplexity-key",
            "gemini": "test-gemini-key",
            "anthropic": "test-anthropic-key"
        }

    def test_main_with_all_apis(self):
        """Test main function calling all APIs"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as config_file:
            json.dump(self.test_config, config_file)
            config_filename = config_file.name
            
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as output_file:
            output_filename = output_file.name
            
        try:
            test_args = [
                'ai_api_comparison.py',
                '--prompt', 'Test prompt for all APIs',
                '--config', config_filename,
                '--output', output_filename
            ]
            
            with mock.patch.object(sys, 'argv', test_args):
                # Mock all API calls
                with mock.patch('ai_api_comparison.call_openai_api') as mock_openai, \
                     mock.patch('ai_api_comparison.call_perplexity_api') as mock_perplexity, \
                     mock.patch('ai_api_comparison.call_gemini_api') as mock_gemini, \
                     mock.patch('ai_api_comparison.call_anthropic_api') as mock_anthropic:
                    
                    mock_openai.return_value = "OpenAI response"
                    mock_perplexity.return_value = "Perplexity response"
                    mock_gemini.return_value = "Gemini response"
                    mock_anthropic.return_value = "Anthropic response"
                    
                    with mock.patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                        ai_api_comparison.main()
                    
                    # Verify all APIs were called
                    mock_openai.assert_called_once()
                    mock_perplexity.assert_called_once()
                    mock_gemini.assert_called_once()
                    mock_anthropic.assert_called_once()
                    
                    # Verify output mentions all APIs
                    output = mock_stdout.getvalue()
                    self.assertIn("Calling OpenAI API", output)
                    self.assertIn("Calling Perplexity API", output)
                    self.assertIn("Calling Gemini API", output)
                    self.assertIn("Calling Anthropic/Claude API", output)
                    
        finally:
            # Clean up
            for filename in [config_filename, output_filename]:
                if os.path.exists(filename):
                    os.unlink(filename)

    def test_main_with_missing_api_keys(self):
        """Test main function with some missing API keys"""
        partial_config = {
            "openai": "test-openai-key"
            # Other APIs missing
        }
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as config_file:
            json.dump(partial_config, config_file)
            config_filename = config_file.name
            
        try:
            test_args = [
                'ai_api_comparison.py',
                '--prompt', 'Test prompt',
                '--config', config_filename
            ]
            
            with mock.patch.object(sys, 'argv', test_args):
                with mock.patch('ai_api_comparison.call_openai_api') as mock_openai:
                    mock_openai.return_value = "OpenAI response"
                    
                    with mock.patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                        ai_api_comparison.main()
                    
                    output = mock_stdout.getvalue()
                    self.assertIn("Calling OpenAI API", output)
                    self.assertIn("Skipping Perplexity API", output)
                    self.assertIn("Skipping Gemini API", output)
                    self.assertIn("Skipping Anthropic/Claude API", output)
                    
        finally:
            if os.path.exists(config_filename):
                os.unlink(config_filename)


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)
