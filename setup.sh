#!/bin/bash

# Meeting Summarizer Setup Script
echo "🎤 Setting up AI-Powered Meeting Transcript Summarizer"
echo "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" "=" 

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

echo "✅ Python 3 found"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is required but not installed."
    exit 1
fi

echo "✅ pip3 found"

# Install dependencies
echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Create necessary directories
echo "📁 Creating output directories..."
mkdir -p output
mkdir -p batch_output
mkdir -p examples_output

echo "✅ Directories created"

# Check for OpenAI API key
if [ -z "$OPENAI_API_KEY" ]; then
    echo ""
    echo "⚠️  OpenAI API Key Setup Required"
    echo "Please set your OpenAI API key:"
    echo "   export OPENAI_API_KEY='your-api-key-here'"
    echo ""
    echo "Or create a .env file:"
    echo "   cp .env.example .env"
    echo "   # Edit .env and add your API key"
    echo ""
else
    echo "✅ OpenAI API key found in environment"
fi

# Make scripts executable
chmod +x main.py
chmod +x cli.py
chmod +x web_app.py
chmod +x examples.py

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "📋 Quick Start Commands:"
echo "   1. Create sample transcript:    python3 cli.py sample"
echo "   2. Analyze transcript:          python3 cli.py analyze sample_meeting_transcript.txt"
echo "   3. Run web interface:           streamlit run web_app.py"
echo "   4. See usage examples:          python3 examples.py"
echo ""
echo "📚 For more information, see README.md"