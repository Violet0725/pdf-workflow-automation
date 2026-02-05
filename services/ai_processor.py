"""
OpenAI GPT-4o document processing service.

Transforms PDF text content into structured insights:
- Executive Summary
- Key Terms
- Tweet Thread Draft
"""

import json
from dataclasses import dataclass
from openai import OpenAI

SYSTEM_PROMPT = """
You are an elite Knowledge Management AI. Your goal is to transform dense technical documents into high-value, actionable insights.

**Input:**
You will receive the raw text of a PDF document.

**Instructions:**
1. **Analyze:** Read the text and identify the core value proposition and key arguments.
2. **Key Terms:** Extract the 5 most critical technical terms or entities.
3. **Summary:** Write a 3-sentence executive summary.
4. **Tweet Thread:** Draft a 3-tweet thread promoting this document. The tone should be "Twitter Tech Thought Leader"—insightful, slightly provocative, and using emojis.

**Output Format:**
You MUST return the response in strict JSON format with the following schema:
{
  "summary": "string",
  "key_terms": ["string", "string"],
  "tweet_thread": ["tweet 1", "tweet 2", "tweet 3"]
}
"""


@dataclass
class DocumentAnalysis:
    """Structured result from AI document analysis."""
    summary: str
    key_terms: list[str]
    tweet_thread: list[str]
    
    @classmethod
    def from_json(cls, json_str: str) -> "DocumentAnalysis":
        """
        Parse JSON response from OpenAI into DocumentAnalysis.
        
        Args:
            json_str: JSON string with summary, key_terms, tweet_thread.
            
        Returns:
            DocumentAnalysis instance.
            
        Raises:
            ValueError: If JSON is invalid or missing required fields.
        """
        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON response: {e}")
        
        required_fields = ["summary", "key_terms", "tweet_thread"]
        missing = [f for f in required_fields if f not in data]
        if missing:
            raise ValueError(f"Missing required fields: {missing}")
        
        return cls(
            summary=data["summary"],
            key_terms=data["key_terms"],
            tweet_thread=data["tweet_thread"],
        )
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "summary": self.summary,
            "key_terms": self.key_terms,
            "tweet_thread": self.tweet_thread,
        }


def process_document_with_ai(
    client: OpenAI,
    document_text: str,
    model: str = "gpt-4o",
    max_tokens: int = 1500,
) -> DocumentAnalysis | None:
    """
    Process document text through GPT-4o to generate insights.
    
    Args:
        client: Authenticated OpenAI client.
        document_text: Raw text extracted from PDF.
        model: OpenAI model to use (default: gpt-4o).
        max_tokens: Maximum tokens in response.
        
    Returns:
        DocumentAnalysis with summary, key_terms, and tweet_thread,
        or None if processing fails.
    """
    if not client:
        print("[AI Processor] Error: No OpenAI client provided")
        return None
    
    if not document_text or not document_text.strip():
        print("[AI Processor] Error: Empty document text")
        return None
    
    # Truncate very long documents to avoid token limits
    # GPT-4o has 128k context, but we'll be conservative
    max_input_chars = 100000
    if len(document_text) > max_input_chars:
        print(f"[AI Processor] Warning: Truncating document from {len(document_text)} to {max_input_chars} chars")
        document_text = document_text[:max_input_chars] + "\n\n[Document truncated...]"
    
    try:
        print(f"[AI Processor] Sending {len(document_text)} chars to {model}...")
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": document_text}
            ],
            max_tokens=max_tokens,
            temperature=0.7,
            response_format={"type": "json_object"}  # Enforce JSON output
        )
        
        # Extract the response content
        raw_response = response.choices[0].message.content
        
        if not raw_response:
            print("[AI Processor] Error: Empty response from OpenAI")
            return None
        
        # Log token usage
        usage = response.usage
        if usage:
            print(f"[AI Processor] Tokens used - Prompt: {usage.prompt_tokens}, "
                  f"Completion: {usage.completion_tokens}, Total: {usage.total_tokens}")
        
        # Parse the JSON response
        analysis = DocumentAnalysis.from_json(raw_response)
        
        print(f"[AI Processor] Successfully generated analysis")
        print(f"[AI Processor] Summary: {len(analysis.summary)} chars")
        print(f"[AI Processor] Key Terms: {len(analysis.key_terms)} terms")
        print(f"[AI Processor] Tweet Thread: {len(analysis.tweet_thread)} tweets")
        
        return analysis
        
    except json.JSONDecodeError as e:
        print(f"[AI Processor] Error: Failed to parse JSON response: {e}")
        return None
    except ValueError as e:
        print(f"[AI Processor] Error: Invalid response format: {e}")
        return None
    except Exception as e:
        print(f"[AI Processor] Error during processing: {e}")
        return None


def format_for_slack(analysis: DocumentAnalysis, filename: str = "Document") -> str:
    """
    Format the analysis for posting to Slack.
    
    Args:
        analysis: DocumentAnalysis result.
        filename: Name of the processed file.
        
    Returns:
        Formatted Slack message string.
    """
    key_terms_formatted = " • ".join(analysis.key_terms)
    
    message = f"""📄 *New Document Processed: {filename}*

*Summary:*
{analysis.summary}

*Key Terms:*
{key_terms_formatted}
"""
    return message


def format_for_notion(analysis: DocumentAnalysis) -> dict:
    """
    Format the analysis for creating a Notion page.
    
    Args:
        analysis: DocumentAnalysis result.
        
    Returns:
        Dictionary ready for Notion page properties.
    """
    return {
        "summary": analysis.summary,
        "key_terms": analysis.key_terms,
        "tweet_thread": "\n\n".join([
            f"🧵 {i+1}/{len(analysis.tweet_thread)}\n{tweet}" 
            for i, tweet in enumerate(analysis.tweet_thread)
        ]),
    }
