#!/usr/bin/env python3
"""
AI-Powered Meeting Transcript Summarizer with JIRA Integration
Automatically creates JIRA tickets from meeting action items and assigns them to relevant people
"""

import boto3
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging
from jira import JIRA
import re
from dataclasses import dataclass

@dataclass
class ActionItem:
    """Data class for action items extracted from meetings"""
    title: str
    description: str
    assignee: str
    priority: str
    due_date: Optional[str] = None
    labels: List[str] = None
    components: List[str] = None

@dataclass
class JiraConfig:
    """JIRA configuration settings"""
    server: str
    username: str
    api_token: str
    project_key: str
    board_id: str = ""
    default_issue_type: str = "Task"

class BedrockJiraMeetingSummarizer:
    def __init__(self, region: str = "us-east-1", jira_config: Optional[JiraConfig] = None):
        """Initialize the Meeting Summarizer with AWS Bedrock and JIRA integration."""
        self.region = region
        self.jira_config = jira_config
        self.jira_client = None
        
        # Initialize Bedrock client
        try:
            self.bedrock_client = boto3.client(
                'bedrock-runtime',
                region_name=self.region
            )
            print(f"✅ Connected to AWS Bedrock in region: {self.region}")
        except Exception as e:
            raise ValueError(f"Failed to initialize AWS Bedrock client: {str(e)}")
        
        # Initialize JIRA client if config provided
        if self.jira_config:
            self._initialize_jira_client()
        
        # Model configuration
        self.model_id = "anthropic.claude-3-sonnet-20240229-v1:0"
        self.max_tokens = 4000
        self.temperature = 0.3

        # Team member mapping (customize this for your organization)
        self.team_mapping = {
            "product manager": ["sarah", "sarah chen", "pm"],
            "engineering lead": ["mike", "mike rodriguez", "tech lead", "engineering"],
            "design director": ["lisa", "lisa wong", "design", "ui/ux"],
            "data analyst": ["alex", "alex kumar", "analytics", "data"],
            "qa engineer": ["qa", "testing", "quality"],
            "frontend developer": ["frontend", "ui developer"],
            "backend developer": ["backend", "api developer"],
            "devops": ["devops", "infrastructure", "deployment"]
        }

    def _initialize_jira_client(self):
        """Initialize JIRA client connection."""
        try:
            self.jira_client = JIRA(
                server=self.jira_config.server,
                basic_auth=(self.jira_config.username, self.jira_config.api_token)
            )
            print(f"✅ Connected to JIRA: {self.jira_config.server}")
            
            # Test connection
            user = self.jira_client.current_user()
            print(f"🔑 Authenticated as: {user}")
            
        except Exception as e:
            print(f"❌ Failed to connect to JIRA: {str(e)}")
            self.jira_client = None

    def _invoke_bedrock_model(self, prompt: str) -> str:
        """Invoke the Bedrock model with a prompt."""
        try:
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            
            response = self.bedrock_client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(body)
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except Exception as e:
            raise Exception(f"Error invoking Bedrock model: {str(e)}")

    def extract_structured_action_items(self, transcript: str) -> List[ActionItem]:
        """Extract structured action items suitable for JIRA ticket creation."""
        prompt = f"""
You are an expert at extracting action items from meeting transcripts and structuring them for project management tools.

Analyze the following meeting transcript and extract action items in a structured format. For each action item, provide:

1. **Title**: A clear, concise title (max 80 characters)
2. **Description**: Detailed description including context and requirements
3. **Assignee**: The person responsible (extract from the transcript)
4. **Priority**: High, Medium, or Low based on urgency/importance
5. **Due Date**: Extract if mentioned, otherwise leave empty
6. **Labels**: Relevant tags (e.g., frontend, backend, design, research)
7. **Components**: System components affected (e.g., mobile-app, dashboard, API)

Format your response as JSON with this structure:
```json
[
  {{
    "title": "Clear action item title",
    "description": "Detailed description with context and acceptance criteria",
    "assignee": "Person Name",
    "priority": "High|Medium|Low",
    "due_date": "YYYY-MM-DD or null",
    "labels": ["label1", "label2"],
    "components": ["component1", "component2"]
  }}
]
```

Meeting Transcript:
{transcript}

Please extract and structure the action items:
"""
        
        response = self._invoke_bedrock_model(prompt)
        
        # Parse JSON response
        try:
            # Extract JSON from response (in case there's additional text)
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                action_items_data = json.loads(json_str)
                
                action_items = []
                for item in action_items_data:
                    action_items.append(ActionItem(
                        title=item.get('title', ''),
                        description=item.get('description', ''),
                        assignee=item.get('assignee', ''),
                        priority=item.get('priority', 'Medium'),
                        due_date=item.get('due_date'),
                        labels=item.get('labels', []),
                        components=item.get('components', [])
                    ))
                
                return action_items
            else:
                print("❌ Could not extract JSON from response")
                return []
                
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing JSON response: {str(e)}")
            print(f"Raw response: {response}")
            return []

    def _map_assignee_to_jira_user(self, assignee_name: str) -> str:
        """Map assignee name to JIRA username."""
        if not assignee_name:
            return ""
        
        # Convert to lowercase for matching
        assignee_lower = assignee_name.lower()
        
        # Try to find a match in team mapping
        for role, names in self.team_mapping.items():
            for name in names:
                if name in assignee_lower:
                    # Return the first name as JIRA username (customize as needed)
                    return names[0].replace(" ", ".")
        
        # If no match found, return the original name (processed)
        return assignee_name.lower().replace(" ", ".")

    def create_jira_ticket(self, action_item: ActionItem) -> Optional[str]:
        """Create a JIRA ticket from an action item."""
        if not self.jira_client:
            print("❌ JIRA client not initialized")
            return None
        
        try:
            # Map assignee to JIRA username
            jira_assignee = self._map_assignee_to_jira_user(action_item.assignee)
            
            # Prepare issue fields
            issue_fields = {
                'project': {'key': self.jira_config.project_key},
                'summary': action_item.title,
                'description': action_item.description,
                'issuetype': {'name': self.jira_config.default_issue_type},
                'customfield_10413': {'value': 'Media Portal'}  # PI Team field with correct format
            }
            
            # Add priority if specified
            priority_mapping = {
                'High': 'High',
                'Medium': 'Medium', 
                'Low': 'Low'
            }
            if action_item.priority in priority_mapping:
                issue_fields['priority'] = {'name': priority_mapping[action_item.priority]}
            
            # Add due date if specified
            if action_item.due_date:
                issue_fields['duedate'] = action_item.due_date
            
            # Add labels if specified
            if action_item.labels:
                issue_fields['labels'] = action_item.labels
            
            # Create the issue
            new_issue = self.jira_client.create_issue(fields=issue_fields)
            
            # Try to assign the issue
            if jira_assignee:
                try:
                    self.jira_client.assign_issue(new_issue, jira_assignee)
                    print(f"✅ Assigned ticket {new_issue.key} to {jira_assignee}")
                except Exception as e:
                    print(f"⚠️  Could not assign ticket {new_issue.key} to {jira_assignee}: {str(e)}")
            
            print(f"🎫 Created JIRA ticket: {new_issue.key} - {action_item.title}")
            return new_issue.key
            
        except Exception as e:
            print(f"❌ Error creating JIRA ticket: {str(e)}")
            return None

    def process_meeting_and_create_tickets(self, transcript_file: str, max_tickets: int = 1) -> Dict:
        """Process meeting transcript and create JIRA tickets for action items."""
        try:
            # Read transcript
            with open(transcript_file, 'r', encoding='utf-8') as file:
                transcript_text = file.read()
            
            print("🔍 Analyzing meeting transcript for action items...")
            
            # Extract structured action items
            action_items = self.extract_structured_action_items(transcript_text)
            
            # Limit the number of tickets to create
            if action_items and max_tickets > 0:
                action_items = action_items[:max_tickets]
                print(f"📋 Processing {len(action_items)} action item(s) (limited to {max_tickets})")
            
            created_tickets = []
            failed_tickets = []
            
            if action_items:
                print(f"📋 Found {len(action_items)} action items to process")
                
                # Create JIRA tickets
                if self.jira_client:
                    print("🎫 Creating JIRA tickets...")
                    for item in action_items:
                        ticket_key = self.create_jira_ticket(item)
                        if ticket_key:
                            created_tickets.append({
                                'ticket_key': ticket_key,
                                'title': item.title,
                                'assignee': item.assignee
                            })
                        else:
                            failed_tickets.append(item.title)
                else:
                    print("⚠️  JIRA not configured - skipping ticket creation")
            
            # Generate summary
            summary = {
                'transcript_file': transcript_file,
                'action_items_found': len(action_items),
                'tickets_created': len(created_tickets),
                'tickets_failed': len(failed_tickets),
                'created_tickets': created_tickets,
                'failed_tickets': failed_tickets,
                'action_items': [
                    {
                        'title': item.title,
                        'assignee': item.assignee,
                        'priority': item.priority,
                        'description': item.description[:200] + "..." if len(item.description) > 200 else item.description
                    }
                    for item in action_items
                ],
                'timestamp': datetime.now().isoformat()
            }
            
            # Save summary
            summary_file = f"jira_tickets_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(summary_file, 'w', encoding='utf-8') as file:
                json.dump(summary, file, indent=2, ensure_ascii=False)
            
            print(f"📄 Summary saved to: {summary_file}")
            
            return summary
            
        except Exception as e:
            print(f"❌ Error processing meeting: {str(e)}")
            return {}

    def generate_ticket_report(self, summary: Dict) -> str:
        """Generate a markdown report of created tickets."""
        
        report = f"""
# JIRA Tickets Created from Meeting

**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Transcript:** {summary.get('transcript_file', 'N/A')}

## Summary
- **Action Items Found:** {summary.get('action_items_found', 0)}
- **Tickets Created:** {summary.get('tickets_created', 0)}
- **Tickets Failed:** {summary.get('tickets_failed', 0)}

## Created Tickets

"""
        
        for ticket in summary.get('created_tickets', []):
            report += f"### [{ticket['ticket_key']}] {ticket['title']}\n"
            report += f"**Assignee:** {ticket['assignee']}\n"
            
            # Generate URL in the board format if board_id is available
            if self.jira_config and self.jira_config.board_id:
                ticket_url = f"{self.jira_config.server}/jira/software/c/projects/{self.jira_config.project_key}/boards/{self.jira_config.board_id}?selectedIssue={ticket['ticket_key']}"
            else:
                ticket_url = f"{self.jira_config.server}/browse/{ticket['ticket_key']}" if self.jira_config else ""
            
            if ticket_url:
                report += f"**Link:** {ticket_url}\n\n"
        
        if summary.get('failed_tickets'):
            report += "## Failed to Create\n\n"
            for failed in summary['failed_tickets']:
                report += f"- {failed}\n"
        
        report += "\n## All Action Items\n\n"
        for item in summary.get('action_items', []):
            report += f"### {item['title']}\n"
            report += f"**Assignee:** {item['assignee']}\n"
            report += f"**Priority:** {item['priority']}\n"
            report += f"**Description:** {item['description']}\n\n"
        
        report += "\n---\n*Generated automatically from meeting transcript using AWS Bedrock AI*"
        
        return report


def main():
    """Main function to demonstrate JIRA integration."""
    
    # JIRA Configuration - Update these with your JIRA details
    jira_config = JiraConfig(
        server="https://your-domain.atlassian.net",  # Your JIRA URL
        username="your-email@company.com",           # Your JIRA email
        api_token="your-api-token",                  # Your JIRA API token
        project_key="PROJ",                          # Your project key
        default_issue_type="Task"                    # Default issue type
    )
    
    try:
        print("🚀 Initializing Meeting Summarizer with JIRA Integration...")
        
        # For demo purposes, we'll skip JIRA config if not provided
        if jira_config.server == "https://your-domain.atlassian.net":
            print("ℹ️  JIRA configuration not set - running in demo mode")
            summarizer = BedrockJiraMeetingSummarizer()
        else:
            summarizer = BedrockJiraMeetingSummarizer(jira_config=jira_config)
        
        # Process transcript
        transcript_file = "sample_meeting_transcript.txt"
        
        if os.path.exists(transcript_file):
            print(f"🎤 Processing transcript: {transcript_file}")
            
            # Process meeting and create tickets
            summary = summarizer.process_meeting_and_create_tickets(transcript_file)
            
            # Generate report
            if summary:
                report = summarizer.generate_ticket_report(summary)
                
                # Save report
                report_file = f"jira_tickets_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
                with open(report_file, 'w', encoding='utf-8') as file:
                    file.write(report)
                
                print(f"📄 Ticket report saved to: {report_file}")
                
                # Display summary
                print("\n" + "="*60)
                print("🎫 JIRA TICKETS SUMMARY")
                print("="*60)
                print(f"Action Items Found: {summary.get('action_items_found', 0)}")
                print(f"Tickets Created: {summary.get('tickets_created', 0)}")
                
                if summary.get('created_tickets'):
                    print("\nCreated Tickets:")
                    for ticket in summary['created_tickets']:
                        print(f"  • {ticket['ticket_key']}: {ticket['title']} → {ticket['assignee']}")
        else:
            print(f"📁 Transcript file '{transcript_file}' not found.")
            print("   Please ensure the sample transcript exists.")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    main()