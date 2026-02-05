"""
Notion authentication using Integration Token.
"""

from notion_client import Client, APIErrorCode, APIResponseError

from config import Config


def get_notion_client() -> Client | None:
    """
    Initialize and authenticate with the Notion API.
    
    Returns:
        Authenticated Notion client, or None if authentication fails.
    """
    token = Config.NOTION_TOKEN
    
    if not token:
        print("[Notion] Error: NOTION_TOKEN not set")
        return None
    
    try:
        client = Client(auth=token)
        
        # Test the connection by getting the bot user info
        response = client.users.me()
        
        bot_name = response.get("name", "Unknown")
        print(f"[Notion] Authenticated as integration: {bot_name}")
        
        return client
        
    except APIResponseError as e:
        if e.code == APIErrorCode.Unauthorized:
            print(f"[Notion] Authentication failed: Invalid token")
        else:
            print(f"[Notion] API Error: {e.message}")
        return None
    except Exception as e:
        print(f"[Notion] Error during authentication: {e}")
        return None


def test_database_access(client: Client) -> bool:
    """
    Test if the integration has access to the configured database.
    
    Args:
        client: Authenticated Notion client.
        
    Returns:
        True if database is accessible, False otherwise.
    """
    if not client:
        return False
    
    database_id = Config.NOTION_DATABASE_ID
    
    if not database_id:
        print("[Notion] Error: NOTION_DATABASE_ID not set")
        return False
    
    try:
        # Retrieve database to verify access
        database = client.databases.retrieve(database_id=database_id)
        
        db_title = "Untitled"
        title_array = database.get("title", [])
        if title_array:
            db_title = title_array[0].get("plain_text", "Untitled")
        
        print(f"[Notion] Database access confirmed: {db_title}")
        
        # List the database properties for reference
        properties = database.get("properties", {})
        print(f"[Notion] Database has {len(properties)} properties")
        
        return True
        
    except APIResponseError as e:
        if e.code == APIErrorCode.ObjectNotFound:
            print(f"[Notion] Database not found. Ensure it's shared with the integration.")
        else:
            print(f"[Notion] Error accessing database: {e.message}")
        return False
    except Exception as e:
        print(f"[Notion] Error accessing database: {e}")
        return False


def get_database_schema(client: Client) -> dict | None:
    """
    Retrieve the schema/properties of the configured Notion database.
    Useful for understanding what fields are available.
    
    Args:
        client: Authenticated Notion client.
        
    Returns:
        Dictionary of database properties, or None if retrieval fails.
    """
    if not client:
        return None
    
    database_id = Config.NOTION_DATABASE_ID
    
    try:
        database = client.databases.retrieve(database_id=database_id)
        return database.get("properties", {})
    except Exception as e:
        print(f"[Notion] Error retrieving database schema: {e}")
        return None
