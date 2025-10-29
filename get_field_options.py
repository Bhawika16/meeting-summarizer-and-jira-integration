#!/usr/bin/env python3
"""
Get valid values for JIRA custom fields
"""

import os
from dotenv import load_dotenv
from jira import JIRA

# Load environment variables
load_dotenv()

def get_field_options():
    """Get valid options for the PI Team field."""
    
    server = os.getenv('JIRA_SERVER')
    username = os.getenv('JIRA_USERNAME')
    api_token = os.getenv('JIRA_API_TOKEN')
    project_key = 'ECS'
    
    try:
        jira = JIRA(server=server, basic_auth=(username, api_token))
        
        print("🔍 Getting field information for ECS project...")
        
        # Get project metadata including custom fields
        project = jira.project(project_key)
        print(f"Project: {project.name} ({project.key})")
        
        # Get issue types to see what fields are available
        issue_types = jira.issue_types()
        task_type = None
        for it in issue_types:
            if it.name.lower() == 'task':
                task_type = it
                break
        
        if not task_type:
            print("❌ Task issue type not found")
            return
        
        print(f"Using issue type: {task_type.name}")
        
        # Get create meta for the project
        create_meta = jira.createmeta(
            projectKeys=[project_key],
            issuetypeNames=['Task'],
            expand='projects.issuetypes.fields'
        )
        
        if not create_meta['projects']:
            print("❌ No project metadata found")
            return
        
        project_meta = create_meta['projects'][0]
        if not project_meta['issuetypes']:
            print("❌ No issue type metadata found")
            return
        
        task_meta = project_meta['issuetypes'][0]
        fields = task_meta['fields']
        
        print("\n📋 Available fields for Task creation:")
        print("=" * 50)
        
        # Look for the PI Team field (customfield_10413)
        pi_team_field = fields.get('customfield_10413')
        if pi_team_field:
            print(f"\n🎯 PI Team Field (customfield_10413):")
            print(f"   Name: {pi_team_field['name']}")
            print(f"   Required: {pi_team_field['required']}")
            
            # Check if it has allowed values
            if 'allowedValues' in pi_team_field:
                print(f"   Valid Values:")
                for value in pi_team_field['allowedValues']:
                    if isinstance(value, dict):
                        print(f"     - {value.get('name', value.get('value', str(value)))}")
                    else:
                        print(f"     - {value}")
            else:
                print("   Type: Free text field")
        else:
            print("❌ PI Team field (customfield_10413) not found")
        
        # Show other required fields
        print(f"\n📋 All Required Fields:")
        for field_id, field_info in fields.items():
            if field_info.get('required', False):
                field_name = field_info.get('name', field_id)
                print(f"   {field_name} ({field_id}) - Required")
                
                if 'allowedValues' in field_info and field_info['allowedValues']:
                    print(f"     Valid values: {[v.get('name', v.get('value', str(v))) for v in field_info['allowedValues'][:5]]}")
        
        return fields
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None

if __name__ == "__main__":
    get_field_options()