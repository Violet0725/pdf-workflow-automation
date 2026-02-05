"""
PDF Workflow Automation Script

Monitors a Google Drive folder for new PDF files and processes them through:
1. PDF text extraction
2. OpenAI GPT-4o analysis (Summary, Key Terms, Tweet Thread)
3. Slack notification
4. Notion database entry

Usage:
    python main.py              # Run the monitoring loop
    python main.py --test       # Test authentication only
    python main.py --once       # Process once and exit (no loop)
"""

import sys
import time
import signal
from dataclasses import dataclass
from datetime import datetime

from config import Config
from auth import (
    get_drive_service,
    get_openai_client,
    get_slack_client,
    get_notion_client,
)
from auth.google_drive_auth import test_folder_access
from auth.slack_auth import test_channel_access
from auth.notion_auth import test_database_access
from services import (
    get_new_files,
    download_file,
    extract_text_from_pdf,
    process_document_with_ai,
    post_to_slack,
    create_notion_page,
    HistoryTracker,
    DriveFile,
    DocumentAnalysis,
)


# Global flag for graceful shutdown
shutdown_requested = False


def signal_handler(signum, frame):
    """Handle shutdown signals gracefully."""
    global shutdown_requested
    print("\n[Main] Shutdown signal received. Finishing current task...")
    shutdown_requested = True


@dataclass
class ServiceClients:
    """Container for all authenticated service clients."""
    drive: any
    openai: any
    slack: any
    notion: any
    
    def all_connected(self) -> bool:
        """Check if all services are connected."""
        return all([
            self.drive is not None,
            self.openai is not None,
            self.slack is not None,
            self.notion is not None,
        ])


def initialize_services() -> ServiceClients | None:
    """
    Initialize and authenticate all required services.
    
    Returns:
        ServiceClients with all authenticated clients, or None if any fail.
    """
    print("\n" + "=" * 60)
    print("Initializing Services")
    print("=" * 60 + "\n")
    
    # Validate configuration first
    missing = Config.validate()
    if missing:
        print("Missing required configuration:")
        for key in missing:
            print(f"  - {key}")
        print("\nPlease set these values in your .env file.")
        return None
    
    # Initialize each service
    print("Connecting to Google Drive...")
    drive_service = get_drive_service()
    print()
    
    print("Connecting to OpenAI...")
    openai_client = get_openai_client()
    print()
    
    print("Connecting to Slack...")
    slack_client = get_slack_client()
    print()
    
    print("Connecting to Notion...")
    notion_client = get_notion_client()
    print()
    
    clients = ServiceClients(
        drive=drive_service,
        openai=openai_client,
        slack=slack_client,
        notion=notion_client,
    )
    
    return clients


def test_service_access(clients: ServiceClients) -> bool:
    """
    Test access to specific resources (folder, channel, database).
    
    Args:
        clients: Authenticated service clients.
        
    Returns:
        True if all access tests pass, False otherwise.
    """
    print("\n" + "=" * 60)
    print("Testing Resource Access")
    print("=" * 60 + "\n")
    
    results = []
    
    # Test Google Drive folder access
    print("Testing Google Drive folder access...")
    results.append(test_folder_access(clients.drive))
    print()
    
    # Test Slack channel access
    print("Testing Slack channel access...")
    results.append(test_channel_access(clients.slack))
    print()
    
    # Test Notion database access
    print("Testing Notion database access...")
    results.append(test_database_access(clients.notion))
    print()
    
    return all(results)


def process_single_file(
    file: DriveFile,
    clients: ServiceClients,
    history: HistoryTracker
) -> bool:
    """
    Process a single PDF file through the entire workflow.
    
    Args:
        file: DriveFile to process.
        clients: Authenticated service clients.
        history: History tracker instance.
        
    Returns:
        True if processing succeeded, False otherwise.
    """
    print("\n" + "-" * 50)
    print(f"Processing: {file.name}")
    print(f"File ID: {file.id}")
    print(f"Created: {file.created_time}")
    print("-" * 50)
    
    try:
        # Step 1: Download the PDF
        print("\n[Step 1/4] Downloading PDF...")
        pdf_bytes = download_file(clients.drive, file.id)
        if not pdf_bytes:
            raise Exception("Failed to download PDF")
        
        # Step 2: Extract text from PDF
        print("\n[Step 2/4] Extracting text...")
        text = extract_text_from_pdf(pdf_bytes)
        if not text:
            raise Exception("Failed to extract text from PDF (may be image-based or empty)")
        
        # Step 3: Process with OpenAI
        print("\n[Step 3/4] Analyzing with GPT-4o...")
        analysis = process_document_with_ai(clients.openai, text)
        if not analysis:
            raise Exception("Failed to analyze document with OpenAI")
        
        # Step 4a: Post to Slack
        print("\n[Step 4a/4] Posting to Slack...")
        slack_success = post_to_slack(clients.slack, analysis, file.name)
        if not slack_success:
            print("[Warning] Failed to post to Slack, continuing...")
        
        # Step 4b: Create Notion page
        print("\n[Step 4b/4] Creating Notion page...")
        notion_url = create_notion_page(clients.notion, analysis, file.name)
        if not notion_url:
            print("[Warning] Failed to create Notion page, continuing...")
        
        # Mark as successfully processed
        history.mark_processed(
            file_id=file.id,
            filename=file.name,
            success=True,
            notion_url=notion_url
        )
        
        print("\n" + "=" * 50)
        print(f"✓ Successfully processed: {file.name}")
        if notion_url:
            print(f"  Notion: {notion_url}")
        print("=" * 50)
        
        return True
        
    except Exception as e:
        error_msg = str(e)
        print(f"\n✗ Error processing {file.name}: {error_msg}")
        
        # Mark as failed in history
        history.mark_processed(
            file_id=file.id,
            filename=file.name,
            success=False,
            error=error_msg
        )
        
        return False


def run_monitoring_loop(clients: ServiceClients, history: HistoryTracker) -> None:
    """
    Main monitoring loop that polls for new files.
    
    Args:
        clients: Authenticated service clients.
        history: History tracker instance.
    """
    global shutdown_requested
    
    poll_interval = Config.POLL_INTERVAL
    
    print("\n" + "=" * 60)
    print("Starting Monitoring Loop")
    print(f"Folder ID: {Config.GOOGLE_DRIVE_FOLDER_ID}")
    print(f"Poll Interval: {poll_interval} seconds")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    # Register signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    cycle = 0
    
    while not shutdown_requested:
        cycle += 1
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"\n[{timestamp}] Poll cycle #{cycle}")
        
        try:
            # Get list of new files
            processed_ids = history.get_processed_ids()
            new_files = get_new_files(clients.drive, processed_ids)
            
            if not new_files:
                print("No new files found")
            else:
                print(f"Found {len(new_files)} new file(s) to process")
                
                # Process each new file
                for file in new_files:
                    if shutdown_requested:
                        print("Shutdown requested, stopping processing")
                        break
                    
                    process_single_file(file, clients, history)
            
            # Print stats
            stats = history.get_stats()
            print(f"Stats: {stats['total']} total, {stats['successful']} successful, {stats['failed']} failed")
            
        except Exception as e:
            print(f"Error during poll cycle: {e}")
        
        # Wait for next cycle (check for shutdown every second)
        if not shutdown_requested:
            print(f"Sleeping for {poll_interval} seconds...")
            for _ in range(poll_interval):
                if shutdown_requested:
                    break
                time.sleep(1)
    
    print("\n" + "=" * 60)
    print("Monitoring loop stopped")
    print("=" * 60)


def run_once(clients: ServiceClients, history: HistoryTracker) -> None:
    """
    Run a single poll cycle and exit.
    
    Args:
        clients: Authenticated service clients.
        history: History tracker instance.
    """
    print("\n" + "=" * 60)
    print("Running Single Poll Cycle")
    print("=" * 60)
    
    processed_ids = history.get_processed_ids()
    new_files = get_new_files(clients.drive, processed_ids)
    
    if not new_files:
        print("No new files found")
        return
    
    print(f"Found {len(new_files)} new file(s) to process")
    
    for file in new_files:
        process_single_file(file, clients, history)
    
    # Print final stats
    stats = history.get_stats()
    print(f"\nFinal Stats: {stats['total']} total, {stats['successful']} successful, {stats['failed']} failed")


def print_startup_banner():
    """Print application startup banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║         PDF Workflow Automation Script                    ║
    ║                                                           ║
    ║  Google Drive → OpenAI → Slack + Notion                   ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_connection_summary(clients: ServiceClients):
    """Print a summary of service connection status."""
    print("\n" + "=" * 60)
    print("Connection Summary")
    print("=" * 60)
    
    services = [
        ("Google Drive", clients.drive is not None),
        ("OpenAI", clients.openai is not None),
        ("Slack", clients.slack is not None),
        ("Notion", clients.notion is not None),
    ]
    
    for name, connected in services:
        status = "✓ Connected" if connected else "✗ Failed"
        print(f"  {name}: {status}")
    
    print("=" * 60)
    
    if clients.all_connected():
        print("\n✓ All services connected successfully!")
    else:
        print("\n✗ Some services failed to connect. Check the errors above.")


def print_usage():
    """Print usage information."""
    print("""
Usage: python main.py [options]

Options:
    (no args)   Run the continuous monitoring loop
    --test      Test authentication and exit
    --once      Process once and exit (no loop)
    --help      Show this help message
    """)


def main():
    """Main entry point."""
    # Check for help flag
    if "--help" in sys.argv or "-h" in sys.argv:
        print_usage()
        sys.exit(0)
    
    print_startup_banner()
    
    # Check for mode flags
    test_mode = "--test" in sys.argv
    once_mode = "--once" in sys.argv
    
    # Print configuration status
    Config.print_status()
    
    # Initialize all services
    clients = initialize_services()
    
    if clients is None:
        print("\nFailed to initialize services. Exiting.")
        sys.exit(1)
    
    # Print connection summary
    print_connection_summary(clients)
    
    if not clients.all_connected():
        print("\nCannot start monitoring without all services connected.")
        sys.exit(1)
    
    # Test resource access
    if not test_service_access(clients):
        print("\nSome resource access tests failed. Please check your configuration.")
        sys.exit(1)
    
    if test_mode:
        print("\n✓ All tests passed! Authentication is working correctly.")
        print("Run without --test to start the monitoring loop.")
        sys.exit(0)
    
    # Initialize history tracker
    history = HistoryTracker()
    
    if once_mode:
        # Run single poll cycle
        run_once(clients, history)
    else:
        # Run continuous monitoring loop
        run_monitoring_loop(clients, history)
    
    print("\nGoodbye!")


if __name__ == "__main__":
    main()
