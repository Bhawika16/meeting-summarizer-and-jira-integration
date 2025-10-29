#!/usr/bin/env python3
"""
AI-Powered Meeting Transcript Summarizer
Extracts key points, action items, and decisions from meeting transcripts
"""

from phi.agent import Agent
from phi.model.openai import OpenAIChat
from phi.tools.file import FileTools
from phi.tools.python import PythonTools
import os
import json
from datetime import datetime
from typing import Dict, List, Optional

class MeetingSummarizer:
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Meeting Summarizer with OpenAI API key."""
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable.")
        
        # Create specialized agents for different types of analysis
        self.key_points_agent = Agent(
            name="Key Points Extractor",
            model=OpenAIChat(model="gpt-4", api_key=self.api_key),
            tools=[FileTools()],
            instructions="""
            You are an expert at extracting key points from meeting transcripts.
            
            Your task is to:
            1. Identify the main topics discussed
            2. Extract important decisions made
            3. List key insights and takeaways
            4. Note any significant announcements
            5. Highlight important data points or metrics mentioned
            
            Format your response as a structured summary with clear bullet points.
            Be concise but comprehensive. Focus on what's actionable and important.
            """
        )
        
        self.action_items_agent = Agent(
            name="Action Items Extractor",
            model=OpenAIChat(model="gpt-4", api_key=self.api_key),
            tools=[FileTools()],
            instructions="""
            You are an expert at identifying action items and follow-ups from meeting transcripts.
            
            Your task is to:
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
            """
        )
        
        self.participants_agent = Agent(
            name="Participants & Roles Analyzer",
            model=OpenAIChat(model="gpt-4", api_key=self.api_key),
            tools=[FileTools()],
            instructions="""
            You are an expert at analyzing meeting participants and their contributions.
            
            Your task is to:
            1. Identify all meeting participants
            2. Note their roles or titles (if mentioned)
            3. Summarize key contributions from each participant
            4. Identify who led the meeting or different segments
            5. Note any external stakeholders mentioned
            
            Focus on understanding the meeting dynamics and who was involved in key decisions.
            """
        )

    def analyze_transcript(self, transcript_text: str) -> Dict[str, str]:
        """Analyze a meeting transcript and extract key information."""
        
        print("🔍 Analyzing meeting transcript...")
        
        # Extract key points
        print("📝 Extracting key points and decisions...")
        key_points_response = self.key_points_agent.run(
            f"Please analyze this meeting transcript and extract the key points:\n\n{transcript_text}"
        )
        
        # Extract action items
        print("✅ Identifying action items and follow-ups...")
        action_items_response = self.action_items_agent.run(
            f"Please analyze this meeting transcript and extract all action items:\n\n{transcript_text}"
        )
        
        # Analyze participants
        print("👥 Analyzing participants and contributions...")
        participants_response = self.participants_agent.run(
            f"Please analyze this meeting transcript and identify participants and their roles:\n\n{transcript_text}"
        )
        
        return {
            "key_points": key_points_response.content,
            "action_items": action_items_response.content,
            "participants": participants_response.content,
            "timestamp": datetime.now().isoformat()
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

## 🎯 Key Points & Decisions
{analysis['key_points']}

## ✅ Action Items & Follow-ups
{analysis['action_items']}

## 👥 Participants & Contributions
{analysis['participants']}

---
*This summary was generated automatically using AI. Please review for accuracy.*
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
    """Main function to demonstrate the meeting summarizer."""
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Please set your OPENAI_API_KEY environment variable")
        print("   export OPENAI_API_KEY='your-api-key-here'")
        return
    
    try:
        # Initialize the summarizer
        summarizer = MeetingSummarizer()
        
        # Example usage
        transcript_file = "sample_transcript.txt"
        
        if os.path.exists(transcript_file):
            print(f"🎤 Processing transcript: {transcript_file}")
            
            # Analyze the transcript
            analysis = summarizer.process_transcript_file(transcript_file)
            
            # Generate and save reports
            report = summarizer.generate_summary_report(
                analysis, 
                output_file="meeting_summary.md"
            )
            
            # Save JSON for programmatic access
            summarizer.save_json_analysis(analysis, "meeting_analysis.json")
            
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