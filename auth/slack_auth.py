"""
Slack authentication using Bot Token.
"""

from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

from config import Config


def get_slack_client() -> WebClient | None:
    """
    Initialize and authenticate with the Slack API.
    
    Returns:
        Authenticated Slack WebClient, or None if authentication fails.
    """
    bot_token = Config.SLACK_BOT_TOKEN
    
    if not bot_token:
        print("[Slack] Error: SLACK_BOT_TOKEN not set")
        return None
    
    try:
        client = WebClient(token=bot_token)
        
        # Test the connection by calling auth.test
        response = client.auth_test()
        
        if response["ok"]:
            bot_name = response.get("user", "Unknown")
            team_name = response.get("team", "Unknown")
            print(f"[Slack] Authenticated as bot: {bot_name}")
            print(f"[Slack] Workspace: {team_name}")
            return client
        else:
            print(f"[Slack] Authentication failed: {response.get('error')}")
            return None
            
    except SlackApiError as e:
        print(f"[Slack] API Error: {e.response['error']}")
        return None
    except Exception as e:
        print(f"[Slack] Error during authentication: {e}")
        return None


def test_channel_access(client: WebClient) -> bool:
    """
    Test if the bot has access to post in the configured channel.
    
    Args:
        client: Authenticated Slack WebClient.
        
    Returns:
        True if channel is accessible, False otherwise.
    """
    if not client:
        return False
    
    channel_id = Config.SLACK_CHANNEL_ID
    
    if not channel_id:
        print("[Slack] Error: SLACK_CHANNEL_ID not set")
        return False
    
    try:
        # Get channel info to verify access
        response = client.conversations_info(channel=channel_id)
        
        if response["ok"]:
            channel_name = response["channel"].get("name", "Unknown")
            print(f"[Slack] Channel access confirmed: #{channel_name}")
            return True
        else:
            print(f"[Slack] Cannot access channel: {response.get('error')}")
            return False
            
    except SlackApiError as e:
        error = e.response.get("error", "unknown_error")
        if error == "channel_not_found":
            print(f"[Slack] Channel not found. Ensure bot is added to the channel.")
        elif error == "not_in_channel":
            print(f"[Slack] Bot is not a member of the channel. Add the bot first.")
        else:
            print(f"[Slack] Error accessing channel: {error}")
        return False
