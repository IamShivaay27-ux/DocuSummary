import os
import json
import logging
import re
from collections import Counter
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
            logging.error(f"OpenAI summary generation failed: {str(e)}")
            logging.info("Falling back to basic summarization")
            # Fallback to basic summarization
            return self._generate_fallback_summary(text, length)
    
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
    
    def _generate_fallback_summary(self, text, length):
        """Generate summary using basic text processing when OpenAI is unavailable"""
        try:
            logging.info("Using fallback summarization method")
            
            # Generate basic summary
            main_summary = self._basic_summarize(text, length)
            
            # Extract basic key points
            key_points = self._fallback_key_points(text)
            
            # Generate basic metadata
            metadata = self._fallback_metadata(text)
            
            # Add fallback indicator
            main_summary = f"[Basic Summary - OpenAI unavailable]\n\n{main_summary}"
            
            return {
                'main_summary': main_summary,
                'key_points': key_points,
                'metadata': metadata,
                'original_length': len(text),
                'summary_length': length
            }
            
        except Exception as e:
            logging.error(f"Fallback summary generation failed: {str(e)}")
            raise Exception(f"Both AI and fallback summarization failed: {str(e)}")
    
    def _basic_summarize(self, text, length):
        """Basic text summarization using sentence scoring"""
        try:
            # Clean and split into sentences
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
            
            if len(sentences) <= 2:
                return text
            
            # Score sentences based on word frequency and position
            word_freq = self._get_word_frequencies(text)
            sentence_scores = []
            
            for i, sentence in enumerate(sentences):
                score = 0
                words = re.findall(r'\b\w+\b', sentence.lower())
                
                # Score based on important words
                for word in words:
                    if word in word_freq and len(word) > 3:
                        score += word_freq[word]
                
                # Boost score for position (first and last sentences often important)
                if i < 2:  # First sentences
                    score *= 1.3
                elif i >= len(sentences) - 2:  # Last sentences
                    score *= 1.1
                
                sentence_scores.append((score, sentence))
            
            # Sort by score and select top sentences
            sentence_scores.sort(reverse=True)
            
            # Determine number of sentences based on length
            target_sentences = {
                'short': min(2, len(sentences)),
                'medium': min(4, len(sentences)),
                'long': min(6, len(sentences))
            }.get(length, 3)
            
            # Select top sentences and reorder by original position
            top_sentences = sentence_scores[:target_sentences]
            
            # Create summary maintaining original order
            selected_indices = []
            for score, sentence in top_sentences:
                try:
                    idx = sentences.index(sentence)
                    selected_indices.append(idx)
                except ValueError:
                    continue
            
            selected_indices.sort()
            summary_sentences = [sentences[i] for i in selected_indices]
            
            return '. '.join(summary_sentences) + '.'
            
        except Exception as e:
            logging.error(f"Basic summarization failed: {str(e)}")
            # Return first few sentences as last resort
            sentences = re.split(r'[.!?]+', text)[:3]
            return '. '.join(sentences) + '.'
    
    def _get_word_frequencies(self, text):
        """Calculate word frequencies for scoring"""
        words = re.findall(r'\b\w+\b', text.lower())
        word_freq = Counter(words)
        
        # Remove common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 
            'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
            'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'
        }
        
        filtered_freq = {word: freq for word, freq in word_freq.items() 
                        if word not in stop_words and len(word) > 2}
        
        return filtered_freq
    
    def _fallback_key_points(self, text):
        """Extract key points using basic text analysis"""
        try:
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 15]
            
            if len(sentences) <= 3:
                return [s + '.' for s in sentences[:3]]
            
            # Look for sentences with key indicators
            key_indicators = [
                'important', 'significant', 'key', 'main', 'primary', 'essential',
                'critical', 'major', 'fundamental', 'notably', 'especially',
                'particularly', 'specifically', 'therefore', 'thus', 'consequently'
            ]
            
            scored_sentences = []
            word_freq = self._get_word_frequencies(text)
            
            for sentence in sentences:
                score = 0
                lower_sentence = sentence.lower()
                
                # Score for key indicators
                for indicator in key_indicators:
                    if indicator in lower_sentence:
                        score += 2
                
                # Score for frequent important words
                words = re.findall(r'\b\w+\b', lower_sentence)
                for word in words:
                    if word in word_freq and len(word) > 3:
                        score += word_freq[word] * 0.1
                
                # Prefer sentences with numbers/statistics
                if re.search(r'\d+', sentence):
                    score += 1
                
                scored_sentences.append((score, sentence))
            
            # Sort and select top points
            scored_sentences.sort(reverse=True)
            key_points = [sentence + '.' for score, sentence in scored_sentences[:5]]
            
            return key_points[:min(5, len(key_points))]
            
        except Exception as e:
            logging.error(f"Fallback key points extraction failed: {str(e)}")
            # Return first few sentences
            sentences = re.split(r'[.!?]+', text)[:3]
            return [s.strip() + '.' for s in sentences if len(s.strip()) > 10]
    
    def _fallback_metadata(self, text):
        """Generate basic metadata using text analysis"""
        try:
            words = len(text.split())
            reading_time = max(1, words // 200)  # ~200 words per minute
            
            # Basic document type detection
            doc_type = "Text Document"
            lower_text = text.lower()
            
            if any(word in lower_text for word in ['resume', 'cv', 'experience', 'education', 'skills']):
                doc_type = "Resume/CV"
            elif any(word in lower_text for word in ['report', 'analysis', 'study', 'research']):
                doc_type = "Report"
            elif any(word in lower_text for word in ['article', 'news', 'story']):
                doc_type = "Article"
            elif any(word in lower_text for word in ['manual', 'guide', 'instructions', 'tutorial']):
                doc_type = "Guide/Manual"
            
            # Basic tone detection
            tone = "Neutral"
            positive_words = ['excellent', 'great', 'good', 'positive', 'successful', 'achieved']
            negative_words = ['poor', 'bad', 'failed', 'negative', 'unsuccessful', 'problem']
            
            positive_count = sum(1 for word in positive_words if word in lower_text)
            negative_count = sum(1 for word in negative_words if word in lower_text)
            
            if positive_count > negative_count + 2:
                tone = "Positive"
            elif negative_count > positive_count + 2:
                tone = "Negative"
            
            # Extract basic topics (most frequent meaningful words)
            word_freq = self._get_word_frequencies(text)
            top_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:5]
            main_topics = [word.title() for word, freq in top_words if len(word) > 3]
            
            return {
                'actual_word_count': words,
                'estimated_reading_time_minutes': reading_time,
                'main_topics': main_topics,
                'document_type': doc_type,
                'tone': tone
            }
            
        except Exception as e:
            logging.error(f"Fallback metadata generation failed: {str(e)}")
            return {
                'actual_word_count': len(text.split()),
                'estimated_reading_time_minutes': max(1, len(text.split()) // 200),
                'main_topics': [],
                'document_type': 'Unknown',
                'tone': 'Unknown'
            }
