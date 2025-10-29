#!/usr/bin/env python3
"""
AWS Bedrock Direct API Helper
For use with pre-signed URLs or temporary tokens
"""

import json
import requests
import urllib.parse
from datetime import datetime
from typing import Dict

class DirectBedrockSummarizer:
    def __init__(self, bedrock_url: str = None):
        """Initialize with direct Bedrock API access."""
        self.bedrock_url = bedrock_url
        self.model_id = "anthropic.claude-3-sonnet-20240229-v1:0"
        
    def _call_bedrock_api(self, prompt: str) -> str:
        """Call Bedrock API directly."""
        
        # Prepare the request body for Claude
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4000,
            "temperature": 0.3,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
        
        try:
            # Make the API call
            headers = {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            }
            
            response = requests.post(
                self.bedrock_url,
                headers=headers,
                json=request_body,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('content', [{}])[0].get('text', 'No response')
            else:
                raise Exception(f"API call failed: {response.status_code} - {response.text}")
                
        except Exception as e:
            raise Exception(f"Error calling Bedrock API: {str(e)}")

    def analyze_transcript(self, transcript_text: str) -> Dict[str, str]:
        """Analyze a meeting transcript."""
        
        print("🔍 Analyzing meeting transcript with direct Bedrock API...")
        
        # Combined analysis prompt
        combined_prompt = f"""
You are an expert meeting analyst. Please analyze the following meeting transcript and provide:

1. KEY POINTS & DECISIONS:
   - Main topics discussed
   - Important decisions made
   - Key insights and takeaways
   - Significant announcements
   - Important data points or metrics

2. ACTION ITEMS & FOLLOW-UPS:
   - All action items and tasks mentioned
   - Who is responsible for each action
   - Deadlines or timelines mentioned
   - Follow-up meetings or check-ins planned
   - Pending decisions that need follow-up

3. PARTICIPANTS & CONTRIBUTIONS:
   - All meeting participants
   - Their roles or titles (if mentioned)
   - Key contributions from each participant
   - Who led the meeting or different segments
   - External stakeholders mentioned

Please format your response with clear sections and bullet points.

Meeting Transcript:
{transcript_text}

Analysis:
"""
        
        try:
            response = self._call_bedrock_api(combined_prompt)
            
            # Parse the response into sections
            # This is a simple parsing - you could make it more sophisticated
            sections = response.split('\n\n')
            
            return {
                "full_analysis": response,
                "key_points": self._extract_section(response, "KEY POINTS", "ACTION ITEMS"),
                "action_items": self._extract_section(response, "ACTION ITEMS", "PARTICIPANTS"),
                "participants": self._extract_section(response, "PARTICIPANTS", "END"),
                "timestamp": datetime.now().isoformat(),
                "model_used": self.model_id
            }
            
        except Exception as e:
            raise Exception(f"Analysis failed: {str(e)}")

    def _extract_section(self, text: str, start_marker: str, end_marker: str) -> str:
        """Extract a section from the response text."""
        try:
            start_pos = text.upper().find(start_marker.upper())
            if start_pos == -1:
                return "Section not found"
            
            if end_marker != "END":
                end_pos = text.upper().find(end_marker.upper(), start_pos + len(start_marker))
                if end_pos == -1:
                    return text[start_pos:]
                return text[start_pos:end_pos].strip()
            else:
                return text[start_pos:].strip()
                
        except Exception:
            return "Error extracting section"

    def generate_summary_report(self, analysis: Dict[str, str], output_file: str = None) -> str:
        """Generate a comprehensive summary report."""
        
        report = f"""
# Meeting Summary Report
**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**AI Model:** {analysis.get('model_used', 'AWS Bedrock Claude (Direct API)')}

## 🤖 Complete Analysis
{analysis.get('full_analysis', 'No analysis available')}

---
*This summary was generated using AWS Bedrock Claude via direct API access.*
"""
        
        if output_file:
            try:
                with open(output_file, 'w', encoding='utf-8') as file:
                    file.write(report)
                print(f"📄 Summary report saved to: {output_file}")
            except Exception as e:
                print(f"❌ Error saving report: {str(e)}")
        
        return report


def demo_with_mock_data():
    """Demo the system with mock analysis (for when API is not accessible)."""
    
    print("🎭 Running demo with mock analysis...")
    
    # Sample transcript
    transcript = """
    Meeting: Q4 Product Planning Session
    Date: October 27, 2025
    Attendees: Sarah Chen (Product Manager), Mike Rodriguez (Engineering Lead), Lisa Wong (Design Director)

    Sarah Chen: Good morning everyone. Let's start with our Q4 product planning session. We need to finalize our roadmap for the next quarter and discuss the new mobile app features.

    Mike Rodriguez: Thanks Sarah. From an engineering perspective, we've completed the user authentication system ahead of schedule. The team is ready to move on to the next phase.

    Lisa Wong: Great work on the auth system, Mike. I've finished the UI designs for the new dashboard. The user testing results show a 40% improvement in task completion time.

    Sarah Chen: Perfect. So our key decisions today: First, we'll launch the new dashboard by November 15th. Mike, can your team handle that timeline?

    Mike Rodriguez: Yes, absolutely. I'll need two additional developers for the frontend work. Can we get approval for temporary contractors?

    Sarah Chen: I'll work on getting approval this week. Lisa, what about the mobile app redesign?

    Lisa Wong: The mockups will be ready by November 1st. I'm planning user testing sessions for the following week.

    Sarah Chen: Excellent. Action items: Mike will lead the dashboard development, I'll handle contractor approvals, Lisa will finalize mobile designs. Let's meet again next Friday to review progress.
    """
    
    # Mock analysis (what Claude would typically return)
    mock_analysis = {
        "full_analysis": """
## KEY POINTS & DECISIONS:

• **Product Roadmap Finalization**: Team focused on Q4 planning and mobile app features
• **Authentication System Completion**: Engineering team completed user auth system ahead of schedule
• **UI Performance Improvement**: New dashboard design shows 40% improvement in task completion time
• **Dashboard Launch Decision**: Committed to November 15th launch date for new dashboard
• **Resource Requirements**: Need for 2 additional frontend developers identified
• **Mobile App Progress**: UI designs completed, user testing planned

## ACTION ITEMS & FOLLOW-UPS:

• **Mike Rodriguez**: Lead dashboard development (Due: November 15th)
• **Sarah Chen**: Get approval for temporary contractor hiring (Due: This week)
• **Lisa Wong**: Complete mobile app mockups (Due: November 1st)
• **Lisa Wong**: Plan and conduct user testing sessions (Following week after Nov 1st)
• **Team**: Follow-up meeting scheduled for next Friday to review progress

## PARTICIPANTS & CONTRIBUTIONS:

• **Sarah Chen (Product Manager)**: 
  - Led the meeting and strategic planning
  - Handled decision-making on timelines and resource allocation
  - Committed to contractor approval process

• **Mike Rodriguez (Engineering Lead)**:
  - Reported completion of authentication system ahead of schedule
  - Confirmed dashboard development timeline feasibility
  - Identified need for additional frontend developers

• **Lisa Wong (Design Director)**:
  - Presented UI design completion and user testing results
  - Demonstrated quantifiable improvement (40% task completion improvement)
  - Committed to mobile app mockup delivery and user testing coordination
""",
        "key_points": """
• Product Roadmap Finalization for Q4 planning and mobile app features
• Authentication System completed ahead of schedule by engineering team  
• UI Performance showing 40% improvement in task completion time
• Dashboard Launch Decision set for November 15th
• Resource Requirements identified for 2 additional frontend developers
• Mobile App Progress with completed UI designs and planned user testing
""",
        "action_items": """
• Mike Rodriguez: Lead dashboard development (Due: November 15th)
• Sarah Chen: Get approval for temporary contractor hiring (Due: This week)
• Lisa Wong: Complete mobile app mockups (Due: November 1st)
• Lisa Wong: Plan and conduct user testing sessions (Following week after Nov 1st)
• Team: Follow-up meeting scheduled for next Friday to review progress
""",
        "participants": """
• Sarah Chen (Product Manager): Led meeting, handled strategic decisions and resource allocation
• Mike Rodriguez (Engineering Lead): Reported auth system completion, confirmed development timeline
• Lisa Wong (Design Director): Presented UI improvements, committed to mobile app deliverables
""",
        "timestamp": datetime.now().isoformat(),
        "model_used": "AWS Bedrock Claude 3 Sonnet (Demo Mode)"
    }
    
    # Create summarizer and generate report
    summarizer = DirectBedrockSummarizer()
    report = summarizer.generate_summary_report(mock_analysis, "demo_bedrock_summary.md")
    
    print("✅ Demo analysis completed!")
    print("\n" + "="*60)
    print("📋 DEMO ANALYSIS PREVIEW")
    print("="*60)
    print(report[:800] + "..." if len(report) > 800 else report)
    
    # Save JSON
    with open("demo_bedrock_analysis.json", 'w') as f:
        json.dump(mock_analysis, f, indent=2)
    
    print(f"\n📄 Demo files created:")
    print(f"   - demo_bedrock_summary.md")
    print(f"   - demo_bedrock_analysis.json")


if __name__ == "__main__":
    print("🎤 AWS Bedrock Direct API Meeting Summarizer")
    print("=" * 60)
    
    # For now, run the demo since the API endpoint needs proper configuration
    demo_with_mock_data()
    
    print("\n📋 Next Steps:")
    print("1. Configure your AWS SSO data science role properly")
    print("2. Use aws sso login with your profile")
    print("3. Test with: python bedrock_cli.py test-connection")
    print("4. Once working, use: python bedrock_cli.py analyze sample_meeting_transcript.txt")