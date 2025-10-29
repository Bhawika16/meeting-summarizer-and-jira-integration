#!/usr/bin/env python3
"""
Simple JIRA Ticket Creator from Meeting Transcripts
Load this after creating your .env file with JIRA credentials
"""

import os
import json
from datetime import datetime
from typing import Dict, List
from dotenv import load_dotenv
from bedrock_jira_integration import BedrockJiraMeetingSummarizer, JiraConfig

# Load environment variables
load_dotenv()

def create_jira_config_from_env() -> JiraConfig:
    """Create JIRA configuration from environment variables."""
    return JiraConfig(
        server=os.getenv('JIRA_SERVER', ''),
        username=os.getenv('JIRA_USERNAME', ''),
        api_token=os.getenv('JIRA_API_TOKEN', ''),
        project_key=os.getenv('JIRA_PROJECT_KEY', 'PROJ'),
        board_id=os.getenv('JIRA_BOARD_ID', ''),
        default_issue_type=os.getenv('JIRA_DEFAULT_ISSUE_TYPE', 'Task')
    )

def setup_jira_config():
    """Interactive setup for JIRA configuration."""
    print("🔧 JIRA Configuration Setup")
    print("=" * 40)
    
    config = {}
    
    config['JIRA_SERVER'] = input("JIRA Server URL (e.g., https://yourcompany.atlassian.net): ").strip()
    config['JIRA_USERNAME'] = input("JIRA Username/Email: ").strip()
    config['JIRA_API_TOKEN'] = input("JIRA API Token: ").strip()
    config['JIRA_PROJECT_KEY'] = input("JIRA Project Key (e.g., PROJ): ").strip()
    config['JIRA_BOARD_ID'] = input("JIRA Board ID (e.g., 2686, optional): ").strip()
    config['JIRA_DEFAULT_ISSUE_TYPE'] = input("Default Issue Type (default: Task): ").strip() or "Task"
    
    # Save to .env file
    with open('.env', 'w') as f:
        for key, value in config.items():
            f.write(f"{key}={value}\n")
        f.write("\n# AWS Bedrock Settings\n")
        f.write("AWS_REGION=us-east-1\n")
        f.write("BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0\n")
    
    print("\n✅ Configuration saved to .env file")
    return config

def main():
    """Main function with configuration options."""
    
    print("🚀 Meeting Transcript to JIRA Tickets")
    print("=" * 40)
    
    # Check if configuration exists
    if not os.path.exists('.env') or not os.getenv('JIRA_SERVER'):
        print("📝 No JIRA configuration found.")
        choice = input("Would you like to set up JIRA configuration now? (y/n): ").lower().strip()
        
        if choice == 'y':
            setup_jira_config()
            # Reload environment
            load_dotenv()
        else:
            print("ℹ️  Running in demo mode without JIRA integration")
    
    try:
        # Create JIRA config
        jira_config = None
        if os.getenv('JIRA_SERVER') and os.getenv('JIRA_SERVER') != '':
            jira_config = create_jira_config_from_env()
            print(f"🔗 Connecting to JIRA: {jira_config.server}")
        
        # Initialize summarizer
        summarizer = BedrockJiraMeetingSummarizer(
            region=os.getenv('AWS_REGION', 'us-east-1'),
            jira_config=jira_config
        )
        
        # Get transcript file
        transcript_file = input("\nEnter transcript file path (default: sample_meeting_transcript.txt): ").strip()
        if not transcript_file:
            transcript_file = "sample_meeting_transcript.txt"
        
        if not os.path.exists(transcript_file):
            print(f"❌ File not found: {transcript_file}")
            return
        
        print(f"\n🎤 Processing transcript: {transcript_file}")
        
        # Process meeting and create tickets (limit to 1 ticket)
        summary = summarizer.process_meeting_and_create_tickets(transcript_file, max_tickets=1)
        
        if summary:
            # Generate and save report
            report = summarizer.generate_ticket_report(summary)
            report_file = f"jira_tickets_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            
            with open(report_file, 'w', encoding='utf-8') as file:
                file.write(report)
            
            # Display results
            print("\n" + "="*60)
            print("🎫 RESULTS SUMMARY")
            print("="*60)
            print(f"📋 Action Items Found: {summary.get('action_items_found', 0)}")
            print(f"✅ Tickets Created: {summary.get('tickets_created', 0)}")
            print(f"❌ Tickets Failed: {summary.get('tickets_failed', 0)}")
            print(f"📄 Report saved to: {report_file}")
            
            if summary.get('created_tickets'):
                print("\n🎫 Created Tickets:")
                for ticket in summary['created_tickets']:
                    # Generate URL in the board format if board_id is available
                    if jira_config and jira_config.board_id:
                        jira_url = f"{jira_config.server}/jira/software/c/projects/{jira_config.project_key}/boards/{jira_config.board_id}?selectedIssue={ticket['ticket_key']}"
                    else:
                        jira_url = f"{jira_config.server}/browse/{ticket['ticket_key']}" if jira_config else ""
                    
                    print(f"  • [{ticket['ticket_key']}] {ticket['title']}")
                    print(f"    👤 Assigned to: {ticket['assignee']}")
                    if jira_url:
                        print(f"    🔗 Link: {jira_url}")
                    print()
            
            if summary.get('action_items'):
                print("📋 All Action Items:")
                for i, item in enumerate(summary['action_items'], 1):
                    print(f"  {i}. {item['title']}")
                    print(f"     👤 {item['assignee']} | 🚨 {item['priority']}")
                    print(f"     📝 {item['description'][:100]}...")
                    print()
        
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\n🔧 Troubleshooting:")
        print("1. Check your JIRA credentials in .env file")
        print("2. Ensure AWS Bedrock access is configured")
        print("3. Verify the transcript file exists")

if __name__ == "__main__":
    main()