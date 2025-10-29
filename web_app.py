#!/usr/bin/env python3
"""
Web interface for Meeting Transcript Summarizer
Provides a simple web UI for uploading and analyzing transcripts
"""

import streamlit as st
import os
import tempfile
from main import MeetingSummarizer
import json
from datetime import datetime

def main():
    st.set_page_config(
        page_title="🎤 Meeting Summarizer",
        page_icon="🎤",
        layout="wide"
    )
    
    st.title("🎤 AI-Powered Meeting Transcript Summarizer")
    st.markdown("Extract key points, action items, and insights from your meeting transcripts using AI")
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key input
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            value=os.getenv("OPENAI_API_KEY", ""),
            help="Enter your OpenAI API key"
        )
        
        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key
        
        st.divider()
        
        # Output format selection
        output_format = st.selectbox(
            "Output Format",
            ["Summary + JSON", "Summary Only", "JSON Only"],
            help="Choose what type of output you want"
        )
        
        # Analysis options
        st.header("📊 Analysis Options")
        include_participants = st.checkbox("Analyze Participants", value=True)
        include_sentiment = st.checkbox("Include Sentiment Analysis", value=False)
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 Input Transcript")
        
        # File upload option
        uploaded_file = st.file_uploader(
            "Upload Transcript File",
            type=['txt', 'md'],
            help="Upload a text file containing your meeting transcript"
        )
        
        # Text input option
        st.markdown("**Or paste transcript directly:**")
        transcript_text = st.text_area(
            "Meeting Transcript",
            height=400,
            placeholder="Paste your meeting transcript here...",
            help="Copy and paste your meeting transcript"
        )
        
        # Load sample transcript button
        if st.button("📄 Load Sample Transcript"):
            sample_transcript = """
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

Sarah Chen: Excellent. Action items: Mike will lead the dashboard development, I'll handle contractor approvals, Lisa will finalize mobile designs.
"""
            transcript_text = sample_transcript
            st.rerun()
    
    with col2:
        st.header("🔍 Analysis Results")
        
        # Get transcript content
        content_to_analyze = ""
        if uploaded_file is not None:
            content_to_analyze = uploaded_file.read().decode('utf-8')
        elif transcript_text.strip():
            content_to_analyze = transcript_text
        
        # Analyze button
        if st.button("🚀 Analyze Transcript", type="primary", disabled=not content_to_analyze):
            if not os.getenv("OPENAI_API_KEY"):
                st.error("❌ Please provide your OpenAI API key in the sidebar")
            else:
                with st.spinner("🤖 Analyzing your transcript..."):
                    try:
                        # Initialize summarizer
                        summarizer = MeetingSummarizer()
                        
                        # Analyze transcript
                        analysis = summarizer.analyze_transcript(content_to_analyze)
                        
                        # Store results in session state
                        st.session_state.analysis = analysis
                        st.session_state.analyzed = True
                        
                        st.success("✅ Analysis completed!")
                        
                    except Exception as e:
                        st.error(f"❌ Error during analysis: {str(e)}")
        
        # Display results if available
        if hasattr(st.session_state, 'analyzed') and st.session_state.analyzed:
            analysis = st.session_state.analysis
            
            # Create tabs for different sections
            tab1, tab2, tab3, tab4 = st.tabs(["📋 Summary", "🎯 Key Points", "✅ Action Items", "👥 Participants"])
            
            with tab1:
                st.markdown("### 📊 Complete Summary")
                
                # Generate full report
                summarizer = MeetingSummarizer()
                full_report = summarizer.generate_summary_report(analysis)
                st.markdown(full_report)
                
                # Download buttons
                col_a, col_b = st.columns(2)
                with col_a:
                    st.download_button(
                        "📥 Download Markdown",
                        full_report,
                        file_name=f"meeting_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                        mime="text/markdown"
                    )
                
                with col_b:
                    json_data = json.dumps(analysis, indent=2)
                    st.download_button(
                        "📥 Download JSON",
                        json_data,
                        file_name=f"meeting_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
            
            with tab2:
                st.markdown("### 🎯 Key Points & Decisions")
                st.markdown(analysis['key_points'])
            
            with tab3:
                st.markdown("### ✅ Action Items & Follow-ups")
                st.markdown(analysis['action_items'])
            
            with tab4:
                st.markdown("### 👥 Participants & Contributions")
                st.markdown(analysis['participants'])
    
    # Footer
    st.divider()
    st.markdown(
        """
        <div style='text-align: center; color: gray;'>
        🎤 Meeting Transcript Summarizer | 
        <a href='https://github.com/your-repo/meeting-summarizer'>View on GitHub</a>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()