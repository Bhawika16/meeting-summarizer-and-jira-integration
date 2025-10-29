# 🎤 Meeting Transcript Summarizer

A comprehensive tool that extracts key points, action items, and participant insights from meeting transcripts with support for multiple output formats and integrations.

## ✨ Features

- **🎯 Key Points Extraction**: Automatically identifies main topics, decisions, and important insights
- **✅ Action Items Detection**: Finds tasks, responsibilities, deadlines, and follow-ups
- **👥 Participant Analysis**: Analyzes contributions and roles of meeting participants
- **📝 Multiple Output Formats**: Generates both Markdown summaries and JSON data
- **🔄 Batch Processing**: Process multiple transcript files at once
- **🎨 Rich CLI Interface**: Beautiful command-line interface with progress bars
- **🔗 JIRA Integration**: Create tickets directly from meeting action items
- **☁️ AWS Bedrock Support**: Alternative backend for enterprise environments
- **🌐 Web Interface**: Streamlit-based web application

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/your-username/meeting-summarizer.git
cd meeting-summarizer

# Install dependencies
pip install -r requirements.txt

# Set up your API key
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 2. Basic Usage

```bash
# Generate a sample transcript
python cli.py sample

# Analyze a meeting
python cli.py analyze sample_meeting_transcript.txt

# Batch process multiple files
python cli.py batch ./transcripts/ --output ./reports

# Run web interface
streamlit run web_app.py
```
# Process all .txt files in a directory
## ⚙️ Configuration

### OpenAI Setup
1. Get your API key from [OpenAI](https://platform.openai.com/api-keys)
2. Add it to your `.env` file:
```bash
OPENAI_API_KEY=your_openai_api_key_here
```

### AWS Bedrock Setup (Optional)
For enterprise environments, you can use AWS Bedrock:

```bash
# Configure AWS credentials
aws configure

# Test Bedrock connection
python bedrock_cli.py setup-aws

# Use Bedrock for analysis
python bedrock_cli.py analyze sample_meeting_transcript.txt
```

### JIRA Integration (Optional)
To create JIRA tickets from action items:

1. Get your JIRA API token from [Atlassian Account Settings](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Configure JIRA settings:
```bash
cp jira_config_template.env .env
# Edit .env with your JIRA details
```
3. Run with JIRA integration:
```bash
python create_jira_tickets.py
```

## � Output Formats

### Markdown Summary
- **Key Points**: Main topics and decisions
- **Action Items**: Tasks with assignees and deadlines
- **Participants**: Role analysis and contributions
- **Meeting Context**: Date, duration, type

### JSON Data
```json
{
  "key_points": "Extracted main points...",
  "action_items": "Task list with assignments...",
  "participants": "Participant analysis...",
  "timestamp": "2024-01-15T10:30:00",
  "model_used": "Backend model information"
}
```

## 🛠️ Development

### Project Structure
```
meeting-summarizer/
├── cli.py              # Main CLI interface
├── bedrock_cli.py      # AWS Bedrock CLI
├── main.py             # Core summarizer logic
├── web_app.py          # Streamlit web interface
├── requirements.txt    # Python dependencies
├── .env.example        # Environment template
└── examples.py         # Usage examples
```

### Running Tests
```bash
python examples.py
```

## 📋 Command Reference

### CLI Commands
```bash
# Basic analysis
python cli.py analyze <transcript_file>

# Batch processing
python cli.py batch <input_directory>

# Generate sample
python cli.py sample

# Web interface
streamlit run web_app.py
```

### AWS Bedrock Commands
```bash
# Setup and test
python bedrock_cli.py setup-aws
python bedrock_cli.py test-connection

# Analysis
python bedrock_cli.py analyze <transcript_file>
python bedrock_cli.py batch <input_directory>
```

## � Troubleshooting

### Common Issues

**API Key Not Found**
```bash
export OPENAI_API_KEY="your-key-here"
# or add to .env file
```

**AWS Credentials Issues**
```bash
aws configure
# or set environment variables
export AWS_ACCESS_KEY_ID="your-key"
export AWS_SECRET_ACCESS_KEY="your-secret"
```

**JIRA Connection Failed**
- Verify JIRA server URL and credentials
- Check API token permissions
- Ensure project key exists

### Getting Help
1. Check the [troubleshooting guide](TROUBLESHOOTING.md)
2. Review the examples in `examples.py`
3. Open an issue on GitHub

## � License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines and submit pull requests for any improvements.

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the examples