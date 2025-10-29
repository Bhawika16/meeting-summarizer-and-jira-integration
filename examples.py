#!/usr/bin/env python3
"""
Example script showing different ways to use the Meeting Summarizer
"""

import os
from main import MeetingSummarizer

def example_basic_usage():
    """Basic usage example."""
    print("🔹 Basic Usage Example")
    print("-" * 50)
    
    # Sample transcript text
    transcript = """
    Team Standup - October 27, 2025
    
    John: Good morning team. Let's start with our daily standup. Sarah, what did you work on yesterday?
    
    Sarah: I finished the user authentication feature and deployed it to staging. Today I'll start working on the password reset functionality.
    
    Mike: Great work Sarah. I completed the database optimization tasks. The query performance improved by 40%. Today I'll review the pull requests and help with code reviews.
    
    Lisa: I finalized the UI designs for the new dashboard. The client approved them yesterday. I'll start implementing the frontend components today.
    
    John: Excellent progress everyone. Sarah, make sure to coordinate with Lisa on the frontend integration. Mike, can you help Sarah with any backend issues for the password reset?
    
    Mike: Absolutely, I'll be available for support.
    
    John: Perfect. Any blockers? No? Great, let's have a productive day!
    """
    
    try:
        # Initialize summarizer
        summarizer = MeetingSummarizer()
        
        # Analyze the transcript
        analysis = summarizer.analyze_transcript(transcript)
        
        # Print results
        print("✅ Analysis completed!\n")
        print("🎯 KEY POINTS:")
        print(analysis['key_points'][:300] + "...\n")
        
        print("✅ ACTION ITEMS:")
        print(analysis['action_items'][:300] + "...\n")
        
        print("👥 PARTICIPANTS:")
        print(analysis['participants'][:300] + "...\n")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def example_file_processing():
    """Example of processing a transcript file."""
    print("\n🔹 File Processing Example")
    print("-" * 50)
    
    # Create a sample file
    sample_file = "sample_meeting.txt"
    sample_content = """
    Product Review Meeting - October 27, 2025
    Attendees: Emily Chen (PM), David Park (Engineer), Anna Rodriguez (Designer)
    
    Emily: Let's review our Q4 product roadmap. We have three major features to discuss.
    
    David: The API integration is 80% complete. I expect to finish by next Friday. However, we need to update the authentication flow.
    
    Anna: The user research showed that 65% of users prefer the new navigation design. I recommend we implement it in the next sprint.
    
    Emily: Great insights, Anna. David, what resources do you need for the auth updates?
    
    David: I'll need help from the security team for the OAuth implementation. Can we schedule a meeting with them?
    
    Emily: I'll arrange that for this week. Let's also plan a demo for stakeholders next month.
    
    Anna: I'll prepare the design mockups for the demo.
    
    Emily: Perfect. Our action items: David finishes API integration, I'll coordinate with security team, Anna prepares demo mockups.
    """
    
    try:
        # Write sample file
        with open(sample_file, 'w') as f:
            f.write(sample_content)
        
        # Initialize summarizer
        summarizer = MeetingSummarizer()
        
        # Process the file
        print(f"📖 Processing file: {sample_file}")
        analysis = summarizer.process_transcript_file(sample_file)
        
        # Generate reports
        summary_file = "example_summary.md"
        json_file = "example_analysis.json"
        
        summarizer.generate_summary_report(analysis, summary_file)
        summarizer.save_json_analysis(analysis, json_file)
        
        print(f"📄 Summary saved to: {summary_file}")
        print(f"💾 JSON saved to: {json_file}")
        
        # Clean up
        os.remove(sample_file)
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def example_custom_analysis():
    """Example of using individual agents for custom analysis."""
    print("\n🔹 Custom Analysis Example")
    print("-" * 50)
    
    transcript = """
    Budget Planning Meeting - Q4 2025
    
    CFO: We need to allocate budget for next quarter. The revenue is up 25% from last quarter.
    
    Engineering Manager: We need $50,000 for additional cloud infrastructure and $30,000 for new development tools.
    
    Marketing Director: Our campaign ROI is 300%. I recommend increasing the marketing budget by $25,000.
    
    Sales Director: We're 120% of our target. The new CRM system will cost $15,000 but will improve efficiency by 40%.
    
    CFO: Excellent results everyone. I approve the infrastructure and tools budget. Marketing budget approved too. Let's evaluate the CRM system further.
    
    Action items: Engineering will submit detailed infrastructure proposal, Marketing will draft Q1 campaign plan, Sales will provide CRM evaluation report.
    """
    
    try:
        summarizer = MeetingSummarizer()
        
        # Use individual agents for specific analysis
        print("🔍 Extracting financial decisions...")
        financial_analysis = summarizer.key_points_agent.run(
            f"Focus on financial decisions, budget allocations, and ROI metrics in this transcript:\n\n{transcript}"
        )
        
        print("📋 Finding specific deadlines...")
        deadline_analysis = summarizer.action_items_agent.run(
            f"Extract all deadlines, timelines, and time-sensitive tasks from this transcript:\n\n{transcript}"
        )
        
        print("\n💰 FINANCIAL ANALYSIS:")
        print(financial_analysis.content[:400] + "...\n")
        
        print("⏰ DEADLINE ANALYSIS:")
        print(deadline_analysis.content[:400] + "...\n")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def example_batch_processing():
    """Example of processing multiple files."""
    print("\n🔹 Batch Processing Example")
    print("-" * 50)
    
    # Create sample files
    meetings = {
        "standup_oct27.txt": """
        Daily Standup - Oct 27
        Tom: Finished user login feature
        Jane: Working on payment integration
        Action: Tom will help Jane with API issues
        """,
        
        "planning_oct26.txt": """
        Sprint Planning - Oct 26
        Discussed 5 user stories for next sprint
        Estimated 40 story points total
        Assigned tasks to team members
        """,
        
        "review_oct25.txt": """
        Sprint Review - Oct 25
        Demonstrated 3 completed features to stakeholders
        Received positive feedback on UI improvements
        Identified 2 bugs that need immediate attention
        """
    }
    
    try:
        summarizer = MeetingSummarizer()
        
        print("📁 Processing multiple meeting files...")
        
        for filename, content in meetings.items():
            # Create file
            with open(filename, 'w') as f:
                f.write(content)
            
            # Process file
            print(f"   📄 Analyzing {filename}...")
            analysis = summarizer.process_transcript_file(filename)
            
            # Save summary
            summary_file = f"summary_{filename.replace('.txt', '.md')}"
            summarizer.generate_summary_report(analysis, summary_file)
            
            print(f"   ✅ Summary saved to {summary_file}")
            
            # Clean up
            os.remove(filename)
        
        print("\n🎉 Batch processing completed!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def main():
    """Run all examples."""
    print("🎤 Meeting Summarizer - Usage Examples")
    print("=" * 60)
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Please set your OPENAI_API_KEY environment variable")
        print("   export OPENAI_API_KEY='your-api-key-here'")
        return
    
    # Run examples
    example_basic_usage()
    example_file_processing()
    example_custom_analysis()
    example_batch_processing()
    
    print("\n🎉 All examples completed!")
    print("\nNext steps:")
    print("1. Try the CLI: python cli.py sample && python cli.py analyze sample_meeting_transcript.txt")
    print("2. Try the web app: streamlit run web_app.py")
    print("3. Integrate into your workflow using the MeetingSummarizer class")

if __name__ == "__main__":
    main()