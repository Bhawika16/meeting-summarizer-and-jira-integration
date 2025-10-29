#!/usr/bin/env python3
"""
Interactive Meeting Q&A System using AWS Bedrock
Ask questions about meeting transcripts and get specific answers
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
os.environ["AWS_SESSION_TOKEN"] = ""  # Optional, if using temporary credentials

class InteractiveMeetingQA:
    def __init__(self, region_name="us-east-1"):
        """Initialize the Interactive Meeting Q&A system."""
        self.region_name = region_name
        self.transcript_content = ""
        
        try:
            # Initialize Bedrock client
            self.bedrock_client = boto3.client(
                service_name='bedrock-runtime',
                region_name=region_name
            )
            print("✅ AWS Bedrock client initialized successfully")
            
        except Exception as e:
            print(f"❌ Error initializing Bedrock client: {str(e)}")
            raise
    
    def load_transcript(self, file_path: str) -> bool:
        """Load meeting transcript from file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                self.transcript_content = file.read()
            print(f"📖 Transcript loaded from: {file_path}")
            print(f"   Length: {len(self.transcript_content)} characters")
            return True
        except Exception as e:
            print(f"❌ Error loading transcript: {str(e)}")
            return False
    
    def ask_question(self, question: str) -> str:
        """Ask a specific question about the meeting transcript."""
        
        if not self.transcript_content:
            return "❌ No transcript loaded. Please load a transcript first."
        
        # Create a focused prompt for Q&A
        prompt = f"""
You are an expert meeting analyst. Please answer the following question about the meeting transcript provided below.

QUESTION: {question}

Instructions:
- Answer the question directly and specifically
- Use information only from the transcript provided
- If the information isn't available in the transcript, say so clearly
- Provide specific quotes or references when relevant
- Keep the answer focused and concise

Here is the meeting transcript:

<transcript>
{self.transcript_content}
</transcript>

Please provide your answer:
"""
        
        # Prepare the request body for Claude
        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1500,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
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
            return f"❌ Error getting answer: {str(e)}"
    
    def get_suggested_questions(self) -> List[str]:
        """Get suggested questions based on the transcript content."""
        return [
            "What were the main areas discussed in this meeting?",
            "What key decisions were made?",
            "Who are the participants and what are their roles?",
            "What are the action items and deadlines?",
            "What metrics or data points were mentioned?",
            "What are the next steps planned?",
            "What challenges or issues were raised?",
            "What timeline was discussed?",
            "What resources or approvals are needed?",
            "What technical requirements were mentioned?"
        ]
    
    def interactive_session(self):
        """Run an interactive Q&A session."""
        print("\n🎤 Interactive Meeting Q&A Session")
        print("=" * 50)
        
        if not self.transcript_content:
            print("❌ No transcript loaded!")
            return
        
        print(f"📋 Transcript loaded ({len(self.transcript_content)} chars)")
        print("\n💡 Suggested questions:")
        for i, question in enumerate(self.get_suggested_questions(), 1):
            print(f"   {i}. {question}")
        
        print("\n📝 Instructions:")
        print("   • Type your question and press Enter")
        print("   • Type 'quit' or 'exit' to end session")
        print("   • Type 'help' to see suggested questions again")
        print("   • Type a number (1-10) to ask a suggested question")
        
        while True:
            print("\n" + "-" * 50)
            user_input = input("❓ Your question: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Session ended. Thank you!")
                break
            
            if user_input.lower() == 'help':
                print("\n💡 Suggested questions:")
                for i, question in enumerate(self.get_suggested_questions(), 1):
                    print(f"   {i}. {question}")
                continue
            
            # Check if user entered a number for suggested questions
            if user_input.isdigit():
                question_num = int(user_input)
                suggested_questions = self.get_suggested_questions()
                if 1 <= question_num <= len(suggested_questions):
                    user_input = suggested_questions[question_num - 1]
                    print(f"📋 Selected question: {user_input}")
                else:
                    print(f"❌ Invalid number. Please enter 1-{len(suggested_questions)}")
                    continue
            
            if not user_input:
                print("❌ Please enter a question.")
                continue
            
            print(f"\n🤔 Thinking about: {user_input}")
            print("⏳ Getting answer from AI...")
            
            answer = self.ask_question(user_input)
            
            print(f"\n🤖 Answer:")
            print("-" * 30)
            print(answer)

def main():
    """Main function for interactive Q&A."""
    
    print("🎤 Interactive Meeting Q&A System")
    print("=" * 60)
    
    try:
        # Initialize the Q&A system
        qa_system = InteractiveMeetingQA()
        
        # Load the transcript
        transcript_file = "sample_meeting_transcript.txt"
        
        if not os.path.exists(transcript_file):
            print(f"❌ Transcript file '{transcript_file}' not found")
            print("Please ensure the transcript file exists in the current directory.")
            return
        
        if qa_system.load_transcript(transcript_file):
            qa_system.interactive_session()
        else:
            print("❌ Failed to load transcript")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()