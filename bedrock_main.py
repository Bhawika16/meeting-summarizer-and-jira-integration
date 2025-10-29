#!/usr/bin/env python3
"""
AI-Powered Meeting Transcript Summarizer - AWS Bedrock Version
Extracts key points, action items, and decisions from meeting transcripts using AWS Bedrock
"""

import boto3
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import logging

class BedrockMeetingSummarizer:
    def __init__(self, region: str = "us-east-1"):
        """Initialize the Meeting Summarizer with AWS Bedrock."""
        self.region = region
        
        # Initialize Bedrock client
        try:
            self.bedrock_client = boto3.client(
                'bedrock-runtime',
                region_name=self.region
            )
            print(f"✅ Connected to AWS Bedrock in region: {self.region}")
        except Exception as e:
            raise ValueError(f"Failed to initialize AWS Bedrock client: {str(e)}")
        
        # Model configuration
        self.model_id = "anthropic.claude-3-sonnet-20240229-v1:0"  # Claude 3 Sonnet
        self.max_tokens = 4000
        self.temperature = 0.3

    def _invoke_bedrock_model(self, prompt: str) -> str:
        """Invoke the Bedrock model with a prompt."""
        try:
            # Prepare the request body for Claude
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
            
            # Invoke the model
            response = self.bedrock_client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(body)
            )
            
            # Parse the response
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except Exception as e:
            raise Exception(f"Error invoking Bedrock model: {str(e)}")

    def extract_key_points(self, transcript: str) -> str:
        """Extract key points and decisions from the transcript."""
        prompt = f"""
You are an expert at extracting key points from meeting transcripts.

Your task is to analyze the following meeting transcript and:
1. Identify the main topics discussed
2. Extract important decisions made
3. List key insights and takeaways
4. Note any significant announcements
5. Highlight important data points or metrics mentioned

Format your response as a structured summary with clear bullet points.
Be concise but comprehensive. Focus on what's actionable and important.

Meeting Transcript:
{transcript}

Please provide the key points analysis:
"""
        return self._invoke_bedrock_model(prompt)

    def extract_action_items(self, transcript: str) -> str:
        """Extract action items and follow-ups from the transcript."""
        prompt = f"""
You are an expert at identifying action items and follow-ups from meeting transcripts.

Your task is to analyze the following meeting transcript and:
1. Extract all action items and tasks mentioned
2. Identify who is responsible for each action
3. Note any deadlines or timelines mentioned
4. List follow-up meetings or check-ins planned
5. Identify any pending decisions that need follow-up

Format each action item with:
- What needs to be done
- Who is responsible
- When it's due (if mentioned)
- Priority level (if indicated)

Meeting Transcript:
{transcript}

Please provide the action items analysis:
"""
        return self._invoke_bedrock_model(prompt)

    def analyze_participants(self, transcript: str) -> str:
        """Analyze participants and their contributions."""
        prompt = f"""
You are an expert at analyzing meeting participants and their contributions.

Your task is to analyze the following meeting transcript and:
1. Identify all meeting participants
2. Note their roles or titles (if mentioned)
3. Summarize key contributions from each participant
4. Identify who led the meeting or different segments
5. Note any external stakeholders mentioned

Focus on understanding the meeting dynamics and who was involved in key decisions.

Meeting Transcript:
{transcript}

Please provide the participants analysis:
"""
        return self._invoke_bedrock_model(prompt)

    def analyze_transcript(self, transcript_text: str) -> Dict[str, str]:
        """Analyze a meeting transcript and extract key information."""
        
        print("🔍 Analyzing meeting transcript with AWS Bedrock...")
        
        # Extract key points
        print("📝 Extracting key points and decisions...")
        key_points = self.extract_key_points(transcript_text)
        
        # Extract action items
        print("✅ Identifying action items and follow-ups...")
        action_items = self.extract_action_items(transcript_text)
        
        # Analyze participants
        print("👥 Analyzing participants and contributions...")
        participants = self.analyze_participants(transcript_text)
        
        return {
            "key_points": key_points,
            "action_items": action_items,
            "participants": participants,
            "timestamp": datetime.now().isoformat(),
            "model_used": self.model_id
        }

    def process_transcript_file(self, file_path: str) -> Dict[str, str]:
        """Process a transcript file and return analysis."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                transcript_text = file.read()
            
            if not transcript_text.strip():
                raise ValueError("Transcript file is empty")
            
            return self.analyze_transcript(transcript_text)
            
        except FileNotFoundError:
            raise FileNotFoundError(f"Transcript file not found: {file_path}")
        except Exception as e:
            raise Exception(f"Error processing transcript file: {str(e)}")

    def generate_summary_report(self, analysis: Dict[str, str], output_file: str = None) -> str:
        """Generate a comprehensive summary report."""
        
        report = f"""
# Meeting Summary Report
**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**AI Model:** {analysis.get('model_used', 'AWS Bedrock Claude')}

## 🎯 Key Points & Decisions
{analysis['key_points']}

## ✅ Action Items & Follow-ups
{analysis['action_items']}

## 👥 Participants & Contributions
{analysis['participants']}

---
*This summary was generated automatically using AWS Bedrock AI. Please review for accuracy.*
"""
        
        if output_file:
            try:
                with open(output_file, 'w', encoding='utf-8') as file:
                    file.write(report)
                print(f"📄 Summary report saved to: {output_file}")
            except Exception as e:
                print(f"❌ Error saving report: {str(e)}")
        
        return report

    def save_json_analysis(self, analysis: Dict[str, str], output_file: str):
        """Save analysis results as JSON for further processing."""
        try:
            with open(output_file, 'w', encoding='utf-8') as file:
                json.dump(analysis, file, indent=2, ensure_ascii=False)
            print(f"💾 JSON analysis saved to: {output_file}")
        except Exception as e:
            print(f"❌ Error saving JSON: {str(e)}")


def main():
    """Main function to demonstrate the Bedrock meeting summarizer."""
    
    try:
        # Initialize the summarizer
        print("🚀 Initializing AWS Bedrock Meeting Summarizer...")
        summarizer = BedrockMeetingSummarizer()
        
        # Example usage
        transcript_file = "sample_meeting_transcript.txt"
        
        if os.path.exists(transcript_file):
            print(f"🎤 Processing transcript: {transcript_file}")
            
            # Analyze the transcript
            analysis = summarizer.process_transcript_file(transcript_file)
            
            # Generate and save reports
            report = summarizer.generate_summary_report(
                analysis, 
                output_file="bedrock_meeting_summary.md"
            )
            
            # Save JSON for programmatic access
            summarizer.save_json_analysis(analysis, "bedrock_meeting_analysis.json")
            
            print("\n" + "="*60)
            print("📋 MEETING SUMMARY PREVIEW")
            print("="*60)
            print(report[:500] + "..." if len(report) > 500 else report)
            
        else:
            print(f"📁 Transcript file '{transcript_file}' not found.")
            print("   Please create a sample transcript file or specify an existing file.")
            
            # Create a sample transcript for demonstration
            create_sample_transcript(transcript_file)
            print(f"✨ Created sample transcript: {transcript_file}")
            print("   Run the script again to process it!")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("\n🔧 Troubleshooting:")
        print("1. Ensure you have AWS credentials configured")
        print("2. Check that you have access to AWS Bedrock")
        print("3. Verify the Claude model is available in your region")


def create_sample_transcript(filename: str):
    """Create a sample meeting transcript for demonstration."""
    sample_transcript = """
Meeting: Q4 Product Planning Session
Date: October 27, 2025
Attendees: Sarah Chen (Product Manager), Mike Rodriguez (Engineering Lead), Lisa Wong (Design Director), Alex Kumar (Data Analyst)

Sarah Chen: Good morning everyone. Let's start with our Q4 product planning session. We need to finalize our roadmap for the next quarter and discuss the new mobile app features.

Mike Rodriguez: Thanks Sarah. From an engineering perspective, we've completed the user authentication system ahead of schedule. The team is ready to move on to the next phase.

Lisa Wong: Great work on the auth system, Mike. I've finished the UI designs for the new dashboard. The user testing results show a 40% improvement in task completion time compared to our current interface.

Alex Kumar: That's excellent news, Lisa. The analytics show our mobile user base has grown 65% this quarter. We should prioritize mobile-first features.

Sarah Chen: Perfect. So our key decisions today: First, we'll launch the new dashboard by November 15th. Mike, can your team handle that timeline?

Mike Rodriguez: Yes, absolutely. I'll need two additional developers for the frontend work. Can we get approval for temporary contractors?

Sarah Chen: I'll work on getting approval this week. Lisa, what about the mobile app redesign?

Lisa Wong: The mockups will be ready by November 1st. I'm planning user testing sessions for the following week. We should be able to start development by mid-November.

Alex Kumar: I'll set up the analytics tracking for the new features. We need to monitor user engagement and conversion rates closely.

Sarah Chen: Excellent. Action items: Mike will lead the dashboard development, I'll handle contractor approvals, Lisa will finalize mobile designs, and Alex will implement analytics. Let's meet again next Friday to review progress.

Mike Rodriguez: Sounds good. One more thing - we should consider the API rate limiting for the new features. I'll document the technical requirements this week.

Sarah Chen: Perfect. Meeting adjourned. Thanks everyone!
"""
    
    with open(filename, 'w', encoding='utf-8') as file:
        file.write(sample_transcript)


if __name__ == "__main__":
    main()