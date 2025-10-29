#!/usr/bin/env python3
"""
List available JIRA projects
"""

import os
from dotenv import load_dotenv
from jira import JIRA

# Load environment variables
load_dotenv()

def list_jira_projects():
    """List all available JIRA projects."""
    
    server = os.getenv('JIRA_SERVER')
    username = os.getenv('JIRA_USERNAME')
    api_token = os.getenv('JIRA_API_TOKEN')
    
    try:
        print("🔍 Listing available JIRA projects...")
        
        jira = JIRA(server=server, basic_auth=(username, api_token))
        
        # Get all projects
        projects = jira.projects()
        
        if not projects:
            print("❌ No projects found or no access to any projects")
            return
        
        print(f"\n📋 Found {len(projects)} available projects:")
        print("=" * 60)
        
        for project in projects:
            print(f"🔑 Key: {project.key}")
            print(f"📝 Name: {project.name}")
            print(f"🔗 URL: {server}/browse/{project.key}")
            print("-" * 40)
        
        # Show current configuration
        current_key = os.getenv('JIRA_PROJECT_KEY', '')
        print(f"\n⚙️  Current project key in .env: '{current_key}'")
        
        if projects:
            print(f"\n💡 To update your project key, choose one from above and update JIRA_PROJECT_KEY in your .env file")
            
            # Suggest the first project if current one is invalid
            if current_key not in [p.key for p in projects]:
                suggested_key = projects[0].key
                print(f"🔧 Suggestion: Update JIRA_PROJECT_KEY to '{suggested_key}' in your .env file")
        
    except Exception as e:
        print(f"❌ Error listing projects: {str(e)}")

if __name__ == "__main__":
    list_jira_projects()