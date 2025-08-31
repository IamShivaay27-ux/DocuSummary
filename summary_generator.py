import os
import json
import logging
from openai import OpenAI

class SummaryGenerator:
    """Generate AI-powered summaries using OpenAI GPT-5"""
    
    def __init__(self):
        self.openai_api_key = os.environ.get("OPENAI_API_KEY")
        if not self.openai_api_key:
            raise Exception("OPENAI_API_KEY environment variable is required")
        
        self.client = OpenAI(api_key=self.openai_api_key)
        
        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        self.model = "gpt-5"
    
    def generate_summary(self, text, length='medium'):
        """
        Generate a summary of the provided text
        
        Args:
            text (str): Text content to summarize
            length (str): Summary length - 'short', 'medium', or 'long'
            
        Returns:
            dict: Summary data including main summary, key points, and metadata
        """
        try:
            if not text or not text.strip():
                raise Exception("No text provided for summarization")
            
            # Validate text length
            if len(text.strip()) < 50:
                raise Exception("Text too short for meaningful summarization")
            
            # Generate main summary
            main_summary = self._generate_main_summary(text, length)
            
            # Extract key points
            key_points = self._extract_key_points(text)
            
            # Generate metadata
            metadata = self._generate_metadata(text)
            
            return {
                'main_summary': main_summary,
                'key_points': key_points,
                'metadata': metadata,
                'original_length': len(text),
                'summary_length': length
            }
            
        except Exception as e:
            logging.error(f"Summary generation failed: {str(e)}")
            raise Exception(f"Failed to generate summary: {str(e)}")
    
    def _generate_main_summary(self, text, length):
        """Generate the main summary based on specified length"""
        
        length_configs = {
            'short': {
                'word_count': '50-100',
                'description': 'very concise',
                'focus': 'only the most essential points'
            },
            'medium': {
                'word_count': '150-250',
                'description': 'balanced',
                'focus': 'key points with some supporting details'
            },
            'long': {
                'word_count': '300-500',
                'description': 'comprehensive',
                'focus': 'detailed coverage of all important aspects'
            }
        }
        
        config = length_configs.get(length, length_configs['medium'])
        
        prompt = f"""
Please provide a {config['description']} summary of the following text in {config['word_count']} words.
Focus on {config['focus']}.

Make the summary clear, well-structured, and easy to understand.
Preserve the main ideas and important details while maintaining readability.

Text to summarize:
{text}

Please respond with just the summary text, no additional formatting or explanations.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert document summarizer. Create clear, accurate summaries that capture the essence of the original text."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=800,
                temperature=0.3
            )
            
            content = response.choices[0].message.content
            return content.strip() if content else ""
            
        except Exception as e:
            logging.error(f"Main summary generation failed: {str(e)}")
            raise Exception(f"Failed to generate main summary: {str(e)}")
    
    def _extract_key_points(self, text):
        """Extract key points from the text"""
        
        prompt = f"""
Analyze the following text and extract the most important key points.
Present them as a bulleted list of 3-7 key points.
Each point should be concise but informative.

Text to analyze:
{text}

Please respond with only the key points in this JSON format:
{{"key_points": ["point 1", "point 2", "point 3", ...]}}
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at identifying key points in documents. Extract the most important and relevant points."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                max_tokens=500,
                temperature=0.2
            )
            
            content = response.choices[0].message.content
            if not content:
                return []
            result = json.loads(content)
            return result.get('key_points', [])
            
        except Exception as e:
            logging.error(f"Key points extraction failed: {str(e)}")
            # Return empty list if extraction fails
            return []
    
    def _generate_metadata(self, text):
        """Generate metadata about the document"""
        
        prompt = f"""
Analyze the following text and provide metadata about it.
Include information about document type, main topics, tone, and estimated reading time.

Text to analyze:
{text}

Please respond in this JSON format:
{{
    "estimated_reading_time_minutes": number,
    "main_topics": ["topic1", "topic2", "topic3"],
    "document_type": "description of document type",
    "tone": "description of tone",
    "word_count": number
}}
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert document analyzer. Provide accurate metadata about document characteristics."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                max_tokens=300,
                temperature=0.1
            )
            
            content = response.choices[0].message.content
            if not content:
                return {
                    'actual_word_count': len(text.split()),
                    'estimated_reading_time_minutes': max(1, len(text.split()) // 200),
                    'main_topics': [],
                    'document_type': 'Unknown',
                    'tone': 'Unknown'
                }
            result = json.loads(content)
            
            # Add actual word count
            result['actual_word_count'] = len(text.split())
            
            return result
            
        except Exception as e:
            logging.error(f"Metadata generation failed: {str(e)}")
            # Return basic metadata if generation fails
            return {
                'actual_word_count': len(text.split()),
                'estimated_reading_time_minutes': max(1, len(text.split()) // 200),
                'main_topics': [],
                'document_type': 'Unknown',
                'tone': 'Unknown'
            }
