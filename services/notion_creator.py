"""
Notion page creation service.
"""

from notion_client import Client
from notion_client.errors import APIResponseError

from config import Config
from .ai_processor import DocumentAnalysis


def create_notion_page(
    client: Client,
    analysis: DocumentAnalysis,
    filename: str,
    source_url: str | None = None,
    database_id: str | None = None
) -> str | None:
    """
    Create a new page in Notion database with document analysis.
    
    Args:
        client: Authenticated Notion client.
        analysis: DocumentAnalysis with summary, key_terms, and tweet_thread.
        filename: Name of the processed file.
        source_url: Optional URL to the source document.
        database_id: Notion database ID (uses config default if not provided).
        
    Returns:
        URL of the created page, or None if creation fails.
    """
    if not client:
        print("[Notion Creator] Error: No Notion client provided")
        return None
    
    db_id = database_id or Config.NOTION_DATABASE_ID
    
    if not db_id:
        print("[Notion Creator] Error: No database ID configured")
        return None
    
    try:
        # Build the page properties and content
        properties = build_page_properties(filename, analysis, source_url)
        children = build_page_content(analysis)
        
        response = client.pages.create(
            parent={"database_id": db_id},
            properties=properties,
            children=children
        )
        
        page_id = response.get("id", "")
        page_url = response.get("url", "")
        
        print(f"[Notion Creator] Page created successfully")
        print(f"[Notion Creator] URL: {page_url}")
        
        return page_url
        
    except APIResponseError as e:
        print(f"[Notion Creator] API Error: {e.message}")
        if "validation_error" in str(e.code):
            print("[Notion Creator] Hint: Check that your database has the required properties")
        return None
    except Exception as e:
        print(f"[Notion Creator] Error creating page: {e}")
        return None


def build_page_properties(
    filename: str,
    analysis: DocumentAnalysis,
    source_url: str | None = None
) -> dict:
    """
    Build Notion page properties.
    
    Expected database properties:
    - Name (title): Document filename
    - Summary (rich_text): Executive summary
    - Key Terms (multi_select): List of key terms
    - Status (select): Processing status
    - Source URL (url): Optional link to source
    
    Args:
        filename: Name of the processed file.
        analysis: DocumentAnalysis result.
        source_url: Optional URL to source document.
        
    Returns:
        Dictionary of Notion page properties.
    """
    properties = {
        # Title property (required for all databases)
        "Name": {
            "title": [
                {
                    "text": {
                        "content": filename
                    }
                }
            ]
        },
        # Rich text property for summary
        "Summary": {
            "rich_text": [
                {
                    "text": {
                        "content": analysis.summary[:2000]  # Notion limit
                    }
                }
            ]
        },
        # Multi-select for key terms
        "Key Terms": {
            "multi_select": [
                {"name": term[:100]} for term in analysis.key_terms  # Notion limit per option
            ]
        },
        # Select for status
        "Status": {
            "select": {
                "name": "Processed"
            }
        }
    }
    
    # Add source URL if provided
    if source_url:
        properties["Source URL"] = {
            "url": source_url
        }
    
    return properties


def build_page_content(analysis: DocumentAnalysis) -> list[dict]:
    """
    Build Notion page content blocks.
    
    Args:
        analysis: DocumentAnalysis result.
        
    Returns:
        List of Notion block dictionaries.
    """
    blocks = [
        # Summary section
        {
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "📋 Summary"}}]
            }
        },
        {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": analysis.summary}}]
            }
        },
        # Divider
        {"object": "block", "type": "divider", "divider": {}},
        
        # Key Terms section
        {
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "🔑 Key Terms"}}]
            }
        },
    ]
    
    # Add each key term as a bullet point
    for term in analysis.key_terms:
        blocks.append({
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": term}}]
            }
        })
    
    # Divider
    blocks.append({"object": "block", "type": "divider", "divider": {}})
    
    # Tweet Thread section
    blocks.append({
        "object": "block",
        "type": "heading_2",
        "heading_2": {
            "rich_text": [{"type": "text", "text": {"content": "🐦 Tweet Thread Draft"}}]
        }
    })
    
    # Add each tweet as a numbered callout
    for i, tweet in enumerate(analysis.tweet_thread, 1):
        blocks.append({
            "object": "block",
            "type": "callout",
            "callout": {
                "rich_text": [
                    {"type": "text", "text": {"content": f"Tweet {i}/{len(analysis.tweet_thread)}\n\n{tweet}"}}
                ],
                "icon": {"emoji": "🧵"},
                "color": "blue_background"
            }
        })
    
    return blocks


def create_simple_page(
    client: Client,
    title: str,
    content: str,
    database_id: str | None = None
) -> str | None:
    """
    Create a simple Notion page with just a title and text content.
    
    Args:
        client: Authenticated Notion client.
        title: Page title.
        content: Page content text.
        database_id: Notion database ID.
        
    Returns:
        URL of created page, or None if creation fails.
    """
    if not client:
        return None
    
    db_id = database_id or Config.NOTION_DATABASE_ID
    
    try:
        response = client.pages.create(
            parent={"database_id": db_id},
            properties={
                "Name": {"title": [{"text": {"content": title}}]}
            },
            children=[
                {
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [{"type": "text", "text": {"content": content}}]
                    }
                }
            ]
        )
        return response.get("url")
    except Exception as e:
        print(f"[Notion Creator] Error: {e}")
        return None
