#!/usr/bin/env python3
"""
Quick Meeting Q&A - Ask a single question about the meeting transcript
Usage: python quick_qa.py "What were the main areas discussed?"
"""

import sys
import os
from interactive_meeting_qa import InteractiveMeetingQA

def main():
    if len(sys.argv) < 2:
        print("Usage: python quick_qa.py \"Your question here\"")
        print("\nExample questions:")
        print("  • \"What were the main areas discussed?\"")
        print("  • \"What decisions were made?\"")
        print("  • \"Who are the participants?\"")
        print("  • \"What are the action items?\"")
        return
    
    question = " ".join(sys.argv[1:])
    
    try:
        # Initialize Q&A system
        qa_system = InteractiveMeetingQA()
        
        # Load transcript
        transcript_file = "sample_meeting_transcript.txt"
        if not qa_system.load_transcript(transcript_file):
            return
        
        print(f"❓ Question: {question}")
        print("⏳ Getting answer...")
        print("-" * 50)
        
        # Get answer
        answer = qa_system.ask_question(question)
        print(answer)
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()