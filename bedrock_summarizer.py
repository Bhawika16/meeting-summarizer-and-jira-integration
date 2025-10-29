#!/usr/bin/env python3
"""
AWS Bedrock Meeting Summarizer with proper credential setup
"""

import os
import boto3
import json
from datetime import datetime
from typing import Dict, List, Optional

# Set AWS credentials from environment variables
# Configure these via AWS CLI or environment variables
# os.environ["AWS_ACCESS_KEY_ID"] = "your_access_key"
# os.environ["AWS_SECRET_ACCESS_KEY"] = "your_secret_key"
os.environ["AWS_SESSION_TOKEN"] = "IQoJb3JpZ2luX2VjEOn//////////wEaCXVzLWVhc3QtMSJIMEYCIQDorqglgbl9jrrQf+yBhJVuj7zGHfrsQ+b0sLs6Gv4v7wIhAIOOUKiPkZ762yrdgNlEnDlNblOmP6wuIQmmA1NoCyRTKtcDCKL//////////wEQBBoMMTUyMzYyNTU4MzY3IgwsWe0afMOOSpBrsmoqqwNUWKvh0ofkqUdH77kH1FnUKVHZF9o7CdhEBY78OHiaL3CqYJPqJ3YmIPk9Kddl62SrjXYJ204OV1/yIZelhsh17+n067m6gonxGNnx7cnVJK8zNZFnSiJYsOywyS4dUAYSuPYtNCTQJPBjF4fLaw7uTwy1X2bx3Idn1RJAIPwzEr5vk9vYD1UsTpWbqU9+RsHrhto/yc1pmDZhR0HG7jrVscykU4a7GtWgL0iE+lor9ZJnrx9v0+3nxJWlYCC7u1qvWS9zemJxewmFH8Yk1zrQJCooGcVnjZixmc+pkcRdqBud20guX2dombEdWlLk1F+OJUmROfUWx2d1fBZ+/ZmZrl8MQ/w/+RuKk4YfF95BJzko2GKrr2daKogIpChHtNrg0j+bsmWvZ+ggW2mxG28kB2gKHvkbdR3T68vEMIKV+uMrOW+KEsXToYfLo7ykque+79KmmHB8mCJtbeOzXwZFf/ZAcaJIKn5dbghuwi58QXhwxyrJQylnrNJ5DCELJ/vl6QAwgT6XtLgYhq8PmgDy4jb2iaKXAAlTqp+574KS7gWWYRGqIkGUQXi+MOnb/McGOqMBXOdBmsdwB/X8uBP8a5ZRSdqXOXScgyV8M1SQSeKQjqf+mekkwOM3xGhfCRpcOPiS54udXGd3eLRD3FzySLSe4bvYtXjwLJvL2DAfeoL1aCndaJooUOdHnXUyMNLlav2qLHYhqWCwKETiD/mWU3ISn7wkeibqeeP8skNu//tU9gEwmQE0l3KSMpdtzhOxVQvfzOIBdDbW5yqGbkTLyvDnO51QNg=="
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"

class BedrockMeetingSummarizer:
    def __init__(self, region_name="us-east-1"):
        """Initialize the Bedrock Meeting Summarizer."""
        self.region_name = region_name
        
        try:
            # Initialize Bedrock client
            self.bedrock_client = boto3.client(
                service_name='bedrock-runtime',
                region_name=region_name
            )
            print("✅ AWS Bedrock client initialized successfully")
            
            # Test connection
            self.test_connection()
            
        except Exception as e:
            print(f"❌ Error initializing Bedrock client: {str(e)}")
            raise
    
    def test_connection(self):
        """Test the AWS Bedrock connection."""
        try:
            # Test with STS to verify credentials
            sts = boto3.client('sts', region_name=self.region_name)
            identity = sts.get_caller_identity()
            print(f"✅ AWS Identity confirmed: {identity.get('Arn', 'Unknown')}")
            
        except Exception as e:
            print(f"⚠️  AWS connection warning: {str(e)}")
    
    def analyze_with_claude(self, prompt: str, transcript: str) -> str:
        """Analyze transcript using Claude via Bedrock."""
        
        full_prompt = f"""
{prompt}

Here is the meeting transcript to analyze:

<transcript>
{transcript}
</transcript>

Please provide a detailed analysis in markdown format.
"""
        
        # Prepare the request body for Claude
        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 2000,
            "messages": [
                {
                    "role": "user",
                    "content": full_prompt
                }
            ]
        })
        
        try:
            # Call Claude via Bedrock
            response = self.bedrock_client.invoke_model(
                modelId="anthropic.claude-3-sonnet-20240229-v1:0",
                body=body,
                contentType="application/json",
                accept="application/json"
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except Exception as e:
            print(f"❌ Error calling Claude: {str(e)}")
            return f"Error analyzing transcript: {str(e)}"
    
    def extract_key_points(self, transcript: str) -> str:
        """Extract key points from the meeting transcript."""
        prompt = """
You are an expert meeting analyst. Please analyze this meeting transcript and extract:

1. **Main Topics Discussed**: List the primary subjects covered
2. **Key Decisions Made**: Important choices or resolutions
3. **Important Insights**: Valuable information or discoveries shared
4. **Significant Announcements**: Any major news or updates
5. **Data Points & Metrics**: Numbers, statistics, or measurements mentioned

Format your response in clear markdown with bullet points under each section.
"""
        
        print("🎯 Extracting key points...")
        return self.analyze_with_claude(prompt, transcript)
    
    def extract_action_items(self, transcript: str) -> str:
        """Extract action items from the meeting transcript."""
        prompt = """
You are an expert at identifying action items and follow-ups from meetings. Please analyze this transcript and extract:

1. **Action Items**: Specific tasks that need to be completed
2. **Responsible Parties**: Who is assigned to each task
3. **Deadlines & Timelines**: When tasks are due (if mentioned)
4. **Follow-up Meetings**: Any scheduled check-ins or next meetings
5. **Pending Decisions**: Issues that need resolution later

For each action item, format as:
- **Task**: What needs to be done
- **Owner**: Who is responsible
- **Due Date**: When it's due (if mentioned)
- **Priority**: High/Medium/Low (if indicated)

Use clear markdown formatting with bullet points.
"""
        
        print("✅ Extracting action items...")
        return self.analyze_with_claude(prompt, transcript)
    
    def analyze_participants(self, transcript: str) -> str:
        """Analyze meeting participants and their contributions."""
        prompt = """
You are an expert at analyzing meeting dynamics and participant contributions. Please analyze this transcript and provide:

1. **Participants Identified**: List all people who spoke
2. **Roles & Titles**: Their positions (if mentioned)
3. **Key Contributions**: Main points each person made
4. **Meeting Leadership**: Who facilitated or led the discussion
5. **Participation Level**: How active each person was
6. **Expertise Areas**: What topics each person contributed to

Format your response in clear markdown with sections for each participant.
"""
        
        print("👥 Analyzing participants...")
        return self.analyze_with_claude(prompt, transcript)
    
    def generate_summary(self, transcript: str) -> Dict[str, str]:
        """Generate complete meeting summary."""
        
        print("🤖 Starting meeting analysis with AWS Bedrock...")
        
        # Extract different components
        key_points = self.extract_key_points(transcript)
        action_items = self.extract_action_items(transcript)
        participants = self.analyze_participants(transcript)
        
        return {
            "key_points": key_points,
            "action_items": action_items,
            "participants": participants,
            "timestamp": datetime.now().isoformat(),
            "analysis_method": "AWS Bedrock - Claude 3 Sonnet"
        }
    
    def create_markdown_report(self, analysis: Dict[str, str], output_file: str = None) -> str:
        """Create a comprehensive markdown report."""
        
        report = f"""# 🎤 Meeting Summary Report
**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Analysis Method:** {analysis.get('analysis_method', 'AWS Bedrock')}

---

## 🎯 Key Points & Decisions
{analysis['key_points']}

---

## ✅ Action Items & Follow-ups
{analysis['action_items']}

---

## 👥 Participants & Contributions
{analysis['participants']}

---
*This summary was generated automatically using AWS Bedrock and Claude AI. Please review for accuracy.*
"""
        
        if output_file:
            try:
                with open(output_file, 'w', encoding='utf-8') as file:
                    file.write(report)
                print(f"📄 Report saved to: {output_file}")
            except Exception as e:
                print(f"❌ Error saving report: {str(e)}")
        
        return report
    
    def save_json_analysis(self, analysis: Dict[str, str], output_file: str):
        """Save analysis as JSON."""
        try:
            with open(output_file, 'w', encoding='utf-8') as file:
                json.dump(analysis, file, indent=2, ensure_ascii=False)
            print(f"💾 JSON analysis saved to: {output_file}")
        except Exception as e:
            print(f"❌ Error saving JSON: {str(e)}")

def main():
    """Main function to test the Bedrock meeting summarizer."""
    
    print("🎤 AWS Bedrock Meeting Transcript Summarizer")
    print("=" * 60)
    
    try:
        # Initialize the summarizer
        summarizer = BedrockMeetingSummarizer()
        
        # Read the sample transcript
        transcript_file = "sample_meeting_transcript.txt"
        
        if os.path.exists(transcript_file):
            print(f"📖 Reading transcript: {transcript_file}")
            
            with open(transcript_file, 'r', encoding='utf-8') as file:
                transcript_content = file.read()
            
            # Analyze the transcript
            analysis = summarizer.generate_summary(transcript_content)
            
            # Create reports
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Markdown report
            md_file = f"bedrock_meeting_summary_{timestamp}.md"
            report = summarizer.create_markdown_report(analysis, md_file)
            
            # JSON data
            json_file = f"bedrock_meeting_analysis_{timestamp}.json"
            summarizer.save_json_analysis(analysis, json_file)
            
            print("\n" + "="*60)
            print("📋 ANALYSIS PREVIEW")
            print("="*60)
            
            # Show preview of key points
            key_points = analysis['key_points']
            preview = key_points[:400] + "..." if len(key_points) > 400 else key_points
            print(f"\n🎯 KEY POINTS:\n{preview}\n")
            
            # Show preview of action items
            action_items = analysis['action_items']
            preview = action_items[:400] + "..." if len(action_items) > 400 else action_items
            print(f"✅ ACTION ITEMS:\n{preview}\n")
            
            print(f"📄 Full report available in: {md_file}")
            print(f"💾 JSON data available in: {json_file}")
            
        else:
            print(f"❌ Transcript file '{transcript_file}' not found")
            print("   Run: python3 cli.py sample  # to create a sample transcript")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("\nTroubleshooting tips:")
        print("1. Verify AWS credentials are correctly set")
        print("2. Ensure you have access to Bedrock in us-east-1")
        print("3. Check if Claude model is available in your account")

if __name__ == "__main__":
    main()