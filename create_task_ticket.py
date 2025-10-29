#!/usr/bin/env python3
"""
Simple JIRA Task Ticket Creator
Creates a single task ticket from meeting analysis
"""

import os
from dotenv import load_dotenv
from jira import JIRA
from datetime import datetime

# Load environment variables
load_dotenv()

def find_writable_project():
    """Find a project where we can create tickets."""
    server = os.getenv('JIRA_SERVER')
    username = os.getenv('JIRA_USERNAME')
    api_token = os.getenv('JIRA_API_TOKEN')
    
    try:
        jira = JIRA(server=server, basic_auth=(username, api_token))
        
        # Test projects that might allow ticket creation
        test_projects = ['ECS', 'PROJ', 'AUTO', 'TEST', 'DEMO']
        
        for project_key in test_projects:
            try:
                project = jira.project(project_key)
                print(f"✅ Found project: {project.name} ({project.key})")
                
                # Try to create a simple test ticket
                test_issue = {
                    'project': {'key': project_key},
                    'summary': 'Test - Delete This Ticket',
                    'description': 'This is a test ticket - please delete',
                    'issuetype': {'name': 'Task'}
                }
                
                # Try creating (this will fail if no permission, but we can catch it)
                try:
                    result = jira.create_issue(fields=test_issue)
                    print(f"✅ Successfully created test ticket: {result.key}")
                    # Delete the test ticket immediately
                    result.delete()
                    print(f"✅ Test ticket deleted. Project {project_key} is writable!")
                    return project_key
                except Exception as e:
                    if "permission" in str(e).lower():
                        print(f"❌ No permission to create tickets in {project_key}")
                    elif "required" in str(e).lower():
                        print(f"⚠️  {project_key} requires additional fields")
                        return project_key  # We can work with this
                    else:
                        print(f"❌ Error with {project_key}: {str(e)}")
                        
            except Exception as e:
                print(f"❌ Cannot access project {project_key}: {str(e)}")
        
        return None
        
    except Exception as e:
        print(f"❌ JIRA connection error: {str(e)}")
        return None

def create_single_task_ticket():
    """Create a single task ticket from the meeting analysis."""
    
    print("🎫 Creating Single Task Ticket from Meeting")
    print("=" * 50)
    
    # Find a writable project
    project_key = find_writable_project()
    
    if not project_key:
        print("❌ No writable projects found. Cannot create tickets.")
        return
    
    print(f"\n🔧 Using project: {project_key}")
    
    # Connect to JIRA
    server = os.getenv('JIRA_SERVER')
    username = os.getenv('JIRA_USERNAME')
    api_token = os.getenv('JIRA_API_TOKEN')
    board_id = os.getenv('JIRA_BOARD_ID', '')
    
    try:
        jira = JIRA(server=server, basic_auth=(username, api_token))
        
        # Create a comprehensive task for the meeting
        summary = "Q4 Product Planning - Action Items from Meeting"
        description = """
# Meeting Summary and Action Items

**Meeting:** Q4 Product Planning Session  
**Date:** October 27, 2025  
**Attendees:** Sarah Chen (Product Manager), Mike Rodriguez (Engineering Lead), Lisa Wong (Design Director), Alex Kumar (Data Analyst)

## Key Decisions Made:
1. Launch new dashboard by November 15th
2. Hire temporary contractors for frontend work
3. Mobile app redesign to start mid-November
4. Analytics tracking for new features

## Action Items:

### 1. Dashboard Development (HIGH PRIORITY)
- **Assignee:** Mike Rodriguez (Engineering Lead)
- **Deadline:** November 15th
- **Details:** Develop and launch new dashboard based on Lisa's designs
- **Requirements:** 40% improvement in task completion time

### 2. Contractor Approval (HIGH PRIORITY)
- **Assignee:** Sarah Chen (Product Manager)
- **Deadline:** This week
- **Details:** Get approval for 2 additional frontend developers

### 3. Mobile App Redesign (HIGH PRIORITY)
- **Assignee:** Lisa Wong (Design Director)
- **Deadline:** Mockups by November 1st, Testing by November 8th
- **Details:** Complete UI mockups and conduct user testing sessions

### 4. Analytics Implementation (MEDIUM PRIORITY)
- **Assignee:** Alex Kumar (Data Analyst)
- **Deadline:** TBD
- **Details:** Set up analytics tracking for user engagement and conversion rates

### 5. API Rate Limiting Documentation (MEDIUM PRIORITY)
- **Assignee:** Mike Rodriguez (Engineering Lead)
- **Deadline:** This week
- **Details:** Document technical requirements for API rate limiting

## Next Meeting:
**Date:** Next Friday  
**Purpose:** Review progress on all action items

---
*This ticket was automatically generated from meeting transcript using AI analysis.*
"""
        
        # Prepare ticket fields
        issue_fields = {
            'project': {'key': project_key},
            'summary': summary,
            'description': description,
            'issuetype': {'name': 'Task'},
            'priority': {'name': 'High'},
            'customfield_10413': {'value': 'Media Portal'}  # PI Team field with correct format
        }
        
        # Add labels
        issue_fields['labels'] = ['meeting', 'q4-planning', 'action-items', 'ai-generated']
        
        print("🎫 Creating comprehensive task ticket...")
        
        # Create the ticket
        new_issue = jira.create_issue(fields=issue_fields)
        
        # Generate the appropriate URL
        if board_id:
            ticket_url = f"{server}/jira/software/c/projects/{project_key}/boards/{board_id}?selectedIssue={new_issue.key}"
        else:
            ticket_url = f"{server}/browse/{new_issue.key}"
        
        print(f"\n✅ Successfully created JIRA ticket!")
        print(f"🎫 Ticket Key: {new_issue.key}")
        print(f"📝 Summary: {summary}")
        print(f"🔗 URL: {ticket_url}")
        print(f"📋 Project: {project_key}")
        print(f"🚨 Priority: High")
        print(f"🏷️  Labels: meeting, q4-planning, action-items, ai-generated")
        
        # Save summary to file
        summary_file = f"task_ticket_created_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(f"# JIRA Task Ticket Created\n\n")
            f.write(f"**Ticket:** [{new_issue.key}]({ticket_url})\n")
            f.write(f"**Summary:** {summary}\n")
            f.write(f"**Project:** {project_key}\n")
            f.write(f"**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"## Description\n{description}\n")
        
        print(f"\n📄 Summary saved to: {summary_file}")
        
        return new_issue.key
        
    except Exception as e:
        print(f"❌ Error creating ticket: {str(e)}")
        
        # If it's a required field error, show what's missing
        if "required" in str(e).lower():
            print("\n💡 This project requires additional fields. Common solutions:")
            print("1. Try a different project key")
            print("2. Contact your JIRA admin to get the required field information")
            print("3. Use a project with fewer required fields")
        
        return None

if __name__ == "__main__":
    create_single_task_ticket()