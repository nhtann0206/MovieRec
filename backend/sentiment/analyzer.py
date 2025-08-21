import google.generativeai as genai  # Correct import statement
import logging
import json
import requests
from typing import Dict, Any, Optional

from ..config.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Gemini client
genai.configure(api_key=settings.GEMINI_API_KEY)  # Configure with API key

def analyze_sentiment(review_text: str) -> Dict[str, Any]:
    """
    Analyze the sentiment of a movie review using Gemini API.
    
    Args:
        review_text: The text of the review to analyze
        
    Returns:
        A dictionary containing:
        - sentiment: "POSITIVE", "NEGATIVE", or "NEUTRAL"
        - score: A float between -1 (most negative) and 1 (most positive)
        - details: Additional details from the analysis
    """
    try:
        # Create the prompt for sentiment analysis
        prompt = f"""
        Analyze the sentiment of this movie review and categorize it as POSITIVE, NEGATIVE, or NEUTRAL. 
        Also provide a sentiment score between -1 (most negative) and 1 (most positive).
        
        Review: "{review_text}"
        
        Return your analysis as JSON with the following structure:
        {{
            "sentiment": "POSITIVE/NEGATIVE/NEUTRAL",
            "score": float_between_minus_1_and_1,
            "keywords": ["list", "of", "important", "sentiment", "words"],
            "explanation": "brief_explanation_of_the_sentiment_analysis"
        }}
        """
        
        # Get response from Gemini model with updated syntax
        model = genai.GenerativeModel("gemini-2.5-flash-lite")
        response = model.generate_content(prompt)
        
        # Parse the JSON response
        result = json.loads(response.text)
        
        # Ensure we have the required fields
        if "sentiment" not in result or "score" not in result:
            logger.warning("Incomplete sentiment analysis result")
            return {
                "sentiment": "NEUTRAL",
                "score": 0.0,
                "details": {"error": "Incomplete analysis"}
            }
        
        return {
            "sentiment": result["sentiment"],
            "score": result["score"],
            "details": {
                "keywords": result.get("keywords", []),
                "explanation": result.get("explanation", "")
            }
        }
    
    except Exception as e:
        logger.error(f"Error in sentiment analysis: {e}")
        # Return neutral sentiment on error
        return {
            "sentiment": "NEUTRAL",
            "score": 0.0,
            "details": {"error": str(e)}
        }

def analyze_sentiment_direct_api(review_text: str, model: str = "gemini-2.0-flash") -> Dict[str, Any]:
    """
    Alternative implementation using direct REST API calls to Gemini.
    
    Args:
        review_text: The text of the review to analyze
        model: The Gemini model to use
        
    Returns:
        A dictionary containing sentiment analysis results
    """
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        
        headers = {
            "Content-Type": "application/json",
            "X-goog-api-key": settings.GEMINI_API_KEY
        }
        
        # Create the prompt for sentiment analysis
        prompt = f"""
        Analyze the sentiment of this movie review and categorize it as POSITIVE, NEGATIVE, or NEUTRAL. 
        Also provide a sentiment score between -1 (most negative) and 1 (most positive).
        
        Review: "{review_text}"
        
        Return your analysis as JSON with the following structure:
        {{
            "sentiment": "POSITIVE/NEGATIVE/NEUTRAL",
            "score": float_between_minus_1_and_1,
            "keywords": ["list", "of", "important", "sentiment", "words"],
            "explanation": "brief_explanation_of_the_sentiment_analysis"
        }}
        """
        
        data = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        }
                    ]
                }
            ]
        }
        
        # Make the API request
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        
        # Parse response
        response_json = response.json()
        
        # Extract text from response
        text_content = response_json.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
        
        # Find JSON in text (in case the model returns additional text)
        import re
        json_match = re.search(r'({.*})', text_content, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
            result = json.loads(json_str)
        else:
            result = json.loads(text_content)
            
        # Ensure we have the required fields
        if "sentiment" not in result or "score" not in result:
            logger.warning("Incomplete sentiment analysis result")
            return {
                "sentiment": "NEUTRAL",
                "score": 0.0,
                "details": {"error": "Incomplete analysis"}
            }
        
        return {
            "sentiment": result["sentiment"],
            "score": result["score"],
            "details": {
                "keywords": result.get("keywords", []),
                "explanation": result.get("explanation", "")
            }
        }
        
    except Exception as e:
        logger.error(f"Error in direct API sentiment analysis: {e}")
        # Return neutral sentiment on error
        return {
            "sentiment": "NEUTRAL",
            "score": 0.0,
            "details": {"error": str(e)}
        }
