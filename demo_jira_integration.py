#!/usr/bin/env python3
"""
Demo: Meeting Transcript to JIRA Tickets
This script demonstrates how the system extracts action items and creates JIRA tickets
"""

import json
from datetime import datetime
from bedrock_jira_integration import BedrockJiraMeetingSummarizer, ActionItem

def demo_action_item_extraction():
    """Demo the action item extraction without JIRA integration."""
    
    print("🚀 Demo: Meeting Transcript Analysis for JIRA Tickets")
    print("=" * 60)
    
    # Initialize without JIRA (demo mode)
    summarizer = BedrockJiraMeetingSummarizer()
    
    # Sample transcript file
    transcript_file = "sample_meeting_transcript.txt"
    
    try:
        # Read transcript
        with open(transcript_file, 'r', encoding='utf-8') as file:
            transcript_text = file.read()
        
        print("📄 Sample Meeting Transcript:")
        print("-" * 40)
        print(transcript_text[:500] + "..." if len(transcript_text) > 500 else transcript_text)
        
        print("\n🔍 Extracting structured action items...")
        
        # Extract action items
        action_items = summarizer.extract_structured_action_items(transcript_text)
        
        print(f"\n📋 Found {len(action_items)} action items:")
        print("=" * 60)
        
        for i, item in enumerate(action_items, 1):
            print(f"\n🎫 Action Item #{i}")
            print(f"📝 Title: {item.title}")
            print(f"👤 Assignee: {item.assignee}")
            print(f"🚨 Priority: {item.priority}")
            print(f"📅 Due Date: {item.due_date or 'Not specified'}")
            print(f"🏷️  Labels: {', '.join(item.labels) if item.labels else 'None'}")
            print(f"🔧 Components: {', '.join(item.components) if item.components else 'None'}")
            print(f"📋 Description: {item.description}")
            print("-" * 40)
        
        # Show what JIRA tickets would be created
        print("\n🎫 JIRA Tickets that would be created:")
        print("=" * 60)
        
        for i, item in enumerate(action_items, 1):
            print(f"\nTicket #{i}:")
            print(f"  Summary: {item.title}")
            print(f"  Assignee: {item.assignee}")
            print(f"  Priority: {item.priority}")
            print(f"  Issue Type: Task")
            print(f"  Project: [YOUR_PROJECT_KEY]")
            
            if item.due_date:
                print(f"  Due Date: {item.due_date}")
            
            if item.labels:
                print(f"  Labels: {', '.join(item.labels)}")
        
        # Save demo results
        demo_results = {
            "demo_timestamp": datetime.now().isoformat(),
            "transcript_file": transcript_file,
            "action_items_found": len(action_items),
            "action_items": [
                {
                    "title": item.title,
                    "assignee": item.assignee,
                    "priority": item.priority,
                    "due_date": item.due_date,
                    "labels": item.labels,
                    "components": item.components,
                    "description": item.description
                }
                for item in action_items
            ]
        }
        
        demo_file = f"demo_jira_extraction_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(demo_file, 'w', encoding='utf-8') as file:
            json.dump(demo_results, file, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Demo results saved to: {demo_file}")
        
        print("\n🔧 To create actual JIRA tickets:")
        print("1. Set up your JIRA credentials in .env file")
        print("2. Run: python create_jira_tickets.py")
        print("3. Or use the full integration script directly")
        
    except FileNotFoundError:
        print(f"❌ Transcript file not found: {transcript_file}")
        print("   Please ensure the sample transcript exists.")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def show_jira_setup_instructions():
    """Show instructions for JIRA setup."""
    
    print("\n" + "="*60)
    print("🔧 JIRA SETUP INSTRUCTIONS")
    print("="*60)
    
    print("""
To enable JIRA ticket creation, you need to:

1. **Get JIRA API Token:**
   - Go to: https://id.atlassian.com/manage-profile/security/api-tokens
   - Click "Create API token"
   - Copy the generated token

2. **Find your JIRA details:**
   - Server URL: https://your-company.atlassian.net
   - Username: Your email address
   - Project Key: Go to your project → Project settings → Details

3. **Create .env file:**
   - Copy jira_config_template.env to .env
   - Update with your actual JIRA credentials

4. **Run the integration:**
   - python create_jira_tickets.py
   
Example .env file:
```
JIRA_SERVER=https://mycompany.atlassian.net
JIRA_USERNAME=john.doe@mycompany.com
JIRA_API_TOKEN=your_api_token_here
JIRA_PROJECT_KEY=PROJ
JIRA_DEFAULT_ISSUE_TYPE=Task
```

🔒 Security Note: Never commit your .env file to version control!
""")

if __name__ == "__main__":
    demo_action_item_extraction()
    show_jira_setup_instructions()