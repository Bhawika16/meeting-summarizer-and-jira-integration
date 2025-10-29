#!/usr/bin/env python3
"""
JIRA Connection Test and Fix
"""

import os
from dotenv import load_dotenv
from jira import JIRA
import json

# Load environment variables
load_dotenv()

def test_jira_connection():
    """Test JIRA connection and provide detailed diagnostics."""
    
    print("🔧 JIRA Connection Diagnostics")
    print("=" * 50)
    
    # Get configuration
    server = os.getenv('JIRA_SERVER', '')
    username = os.getenv('JIRA_USERNAME', '')
    api_token = os.getenv('JIRA_API_TOKEN', '')
    project_key = os.getenv('JIRA_PROJECT_KEY', '')
    
    print(f"Server: {server}")
    print(f"Username: {username}")
    print(f"API Token: {'*' * (len(api_token) - 4)}{api_token[-4:] if len(api_token) > 4 else 'MISSING'}")
    print(f"Project Key: {project_key}")
    
    if not all([server, username, api_token, project_key]):
        print("\n❌ Missing required configuration!")
        return False
    
    try:
        print("\n🔌 Testing JIRA connection...")
        
        # Initialize JIRA client
        jira = JIRA(
            server=server,
            basic_auth=(username, api_token)
        )
        
        # Test authentication
        current_user = jira.current_user()
        print(f"✅ Connected successfully as: {current_user}")
        
        # Test project access
        try:
            project = jira.project(project_key)
            print(f"✅ Project access confirmed: {project.name} ({project.key})")
        except Exception as e:
            print(f"❌ Project access failed: {str(e)}")
            print("💡 Tip: Make sure the project key exists and you have access")
            return False
        
        # Test issue creation capability
        try:
            # Get available issue types
            issue_types = jira.issue_types()
            available_types = [it.name for it in issue_types]
            print(f"✅ Available issue types: {', '.join(available_types)}")
            
            # Check if 'Task' type exists
            task_type = next((it for it in issue_types if it.name.lower() == 'task'), None)
            if not task_type:
                print("⚠️  'Task' issue type not found. Available types listed above.")
            
        except Exception as e:
            print(f"❌ Could not retrieve issue types: {str(e)}")
        
        print("\n✅ JIRA connection test successful!")
        return True
        
    except Exception as e:
        error_msg = str(e)
        print(f"\n❌ JIRA connection failed: {error_msg}")
        
        # Provide specific error guidance
        if "401" in error_msg or "authentication" in error_msg.lower():
            print("\n🔧 Authentication Issue - Possible fixes:")
            print("1. Check your email address is correct")
            print("2. Regenerate your API token at: https://id.atlassian.com/manage-profile/security/api-tokens")
            print("3. Make sure there are no extra spaces in your .env file")
            print("4. Verify you have access to the JIRA instance")
        elif "403" in error_msg:
            print("\n🔧 Permission Issue:")
            print("1. Check if you have access to the JIRA project")
            print("2. Verify your account has necessary permissions")
        elif "404" in error_msg:
            print("\n🔧 Not Found Issue:")
            print("1. Check the JIRA server URL is correct")
            print("2. Verify the project key exists")
        
        return False

def create_test_ticket():
    """Create a test JIRA ticket to verify functionality."""
    
    if not test_jira_connection():
        return
    
    server = os.getenv('JIRA_SERVER')
    username = os.getenv('JIRA_USERNAME')
    api_token = os.getenv('JIRA_API_TOKEN')
    project_key = os.getenv('JIRA_PROJECT_KEY')
    
    try:
        print("\n🎫 Creating test JIRA ticket...")
        
        jira = JIRA(server=server, basic_auth=(username, api_token))
        
        # Create a simple test ticket
        issue_dict = {
            'project': {'key': project_key},
            'summary': 'Test Ticket - Meeting AI Integration',
            'description': 'This is a test ticket created by the Meeting AI system to verify JIRA integration is working correctly.',
            'issuetype': {'name': 'Task'},
            'priority': {'name': 'Medium'},
            'customfield_10413': {'value': 'Media Portal'}  # PI Team field with correct format
        }
        
        new_issue = jira.create_issue(fields=issue_dict)
        
        print(f"✅ Test ticket created successfully!")
        print(f"   Ticket Key: {new_issue.key}")
        print(f"   Link: {server}/browse/{new_issue.key}")
        
        return new_issue.key
        
    except Exception as e:
        print(f"❌ Failed to create test ticket: {str(e)}")
        return None

if __name__ == "__main__":
    print("🚀 JIRA Integration Test")
    print("=" * 30)
    
    if test_jira_connection():
        choice = input("\nWould you like to create a test ticket? (y/n): ").lower().strip()
        if choice == 'y':
            create_test_ticket()
    
    print("\n📋 Next steps:")
    print("1. Fix any issues identified above")
    print("2. Run this test again until successful")
    print("3. Then run: python create_jira_tickets.py")