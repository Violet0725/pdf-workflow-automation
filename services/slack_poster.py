"""
Slack message posting service.
"""

from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

from config import Config
from .ai_processor import DocumentAnalysis


def post_to_slack(
    client: WebClient,
    analysis: DocumentAnalysis,
    filename: str,
    channel_id: str | None = None
) -> bool:
    """
    Post document analysis results to Slack.
    
    Args:
        client: Authenticated Slack WebClient.
        analysis: DocumentAnalysis with summary and key terms.
        filename: Name of the processed file.
        channel_id: Slack channel ID (uses config default if not provided).
        
    Returns:
        True if posting succeeded, False otherwise.
    """
    if not client:
        print("[Slack Poster] Error: No Slack client provided")
        return False
    
    channel = channel_id or Config.SLACK_CHANNEL_ID
    
    if not channel:
        print("[Slack Poster] Error: No channel ID configured")
        return False
    
    try:
        # Build the message with Block Kit for better formatting
        blocks = build_slack_blocks(analysis, filename)
        
        # Fallback text for notifications
        fallback_text = f"New document processed: {filename}"
        
        response = client.chat_postMessage(
            channel=channel,
            text=fallback_text,
            blocks=blocks,
            unfurl_links=False,
            unfurl_media=False
        )
        
        if response["ok"]:
            ts = response.get("ts", "")
            print(f"[Slack Poster] Message posted successfully (ts: {ts})")
            return True
        else:
            print(f"[Slack Poster] Failed to post: {response.get('error')}")
            return False
            
    except SlackApiError as e:
        print(f"[Slack Poster] API Error: {e.response['error']}")
        return False
    except Exception as e:
        print(f"[Slack Poster] Error posting message: {e}")
        return False


def build_slack_blocks(analysis: DocumentAnalysis, filename: str) -> list[dict]:
    """
    Build Slack Block Kit blocks for the message.
    
    Args:
        analysis: DocumentAnalysis result.
        filename: Name of the processed file.
        
    Returns:
        List of Slack block dictionaries.
    """
    # Format key terms as bullet points
    key_terms_text = "\n".join([f"• {term}" for term in analysis.key_terms])
    
    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": f"📄 New Document: {filename}",
                "emoji": True
            }
        },
        {
            "type": "divider"
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Summary*\n{analysis.summary}"
            }
        },
        {
            "type": "divider"
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Key Terms*\n{key_terms_text}"
            }
        },
        {
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": "🤖 Processed by PDF Workflow Automation"
                }
            ]
        }
    ]
    
    return blocks


def post_simple_message(client: WebClient, message: str, channel_id: str | None = None) -> bool:
    """
    Post a simple text message to Slack.
    
    Args:
        client: Authenticated Slack WebClient.
        message: Message text to post.
        channel_id: Slack channel ID (uses config default if not provided).
        
    Returns:
        True if posting succeeded, False otherwise.
    """
    if not client:
        return False
    
    channel = channel_id or Config.SLACK_CHANNEL_ID
    
    try:
        response = client.chat_postMessage(
            channel=channel,
            text=message
        )
        return response["ok"]
    except Exception as e:
        print(f"[Slack Poster] Error: {e}")
        return False
