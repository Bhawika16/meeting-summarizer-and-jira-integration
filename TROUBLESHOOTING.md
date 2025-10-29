# 🔧 Troubleshooting Guide - Meeting Transcript Summarizer

## Common Issues and Solutions

### 🚨 Network/API Access Issues

#### Problem: "Permission denied" or Zscaler blocking
```
Sorry, you don't have permission to visit this site, and it has been blocked by IT.
```

**Solutions:**
1. **Use Demo Mode** (Immediate Solution):
   ```bash
   python3 demo.py
   ```
   
2. **Request IT Access**:
   - Contact your IT department to whitelist `api.openai.com`
   - Request access for business purposes (meeting productivity tools)
   - Include the URLs that need whitelisting:
     - `https://api.openai.com/*`
     - `https://openai.com/*`

3. **Use Personal Network**:
   - Run on personal computer with personal internet
   - Use mobile hotspot temporarily
   - Work from location without corporate firewall

4. **Alternative API Keys**:
   - Try different OpenAI organization if you have multiple
   - Use Azure OpenAI Service (if available in your organization)
   - Consider local LLM alternatives like Ollama

### 🔑 API Key Issues

#### Problem: "OpenAI API key is required"
```bash
export OPENAI_API_KEY="your-actual-api-key-here"
```

#### Problem: "Invalid API key"
- Check API key format (starts with `sk-proj-` or `sk-`)
- Verify key hasn't expired
- Check OpenAI account has credits/billing setup

#### Problem: "Rate limit exceeded"
- Wait a few minutes and retry
- Use smaller transcript files for testing
- Consider upgrading OpenAI plan for higher limits

### 📁 File Issues

#### Problem: "Transcript file not found"
```bash
# Create sample file first
python3 cli.py sample

# Then analyze it
python3 cli.py analyze sample_meeting_transcript.txt
```

#### Problem: "Empty transcript file"
- Check file has content: `cat sample_meeting_transcript.txt`
- Ensure file encoding is UTF-8
- Verify file isn't corrupted

### 🐍 Python/Package Issues

#### Problem: "No module named 'phi'"
```bash
# Reinstall dependencies
python3 -m pip install -r requirements.txt

# Or install specific package
python3 -m pip install phidata
```

#### Problem: "Command not found: python3"
```bash
# Try alternative commands
python --version
python3 --version

# Install Python if needed (macOS)
brew install python
```

#### Problem: Package installation fails
```bash
# Update pip first
python3 -m pip install --upgrade pip

# Install with user flag
python3 -m pip install --user -r requirements.txt

# Try with conda if available
conda install -c conda-forge phidata openai
```

### 🌐 Web Interface Issues

#### Problem: "streamlit: command not found"
```bash
# Install streamlit
python3 -m pip install streamlit

# Run web app
python3 -m streamlit run web_app.py
```

#### Problem: Web app crashes
- Check all dependencies are installed
- Verify API key is set correctly
- Run in demo mode first to test setup

### 🔄 Performance Issues

#### Problem: Analysis takes too long
- Use shorter transcript files for testing
- Check internet connection stability
- Consider using GPT-3.5 instead of GPT-4 (faster, cheaper)

#### Problem: Out of memory errors
- Process smaller transcript chunks
- Close other applications
- Use command line instead of web interface

### 🛠️ Development Issues

#### Problem: Want to modify analysis prompts
- Edit the `instructions` in `main.py`
- Customize agent behavior for your specific needs
- Test with demo mode first

#### Problem: Need different output formats
- Modify `generate_summary_report()` function
- Add new export formats (CSV, XML, etc.)
- Create custom templates

## 🔍 Debugging Commands

### Check System Status
```bash
# Check Python version
python3 --version

# Check installed packages
python3 -m pip list | grep -E "(phidata|openai|typer|rich)"

# Check API key
echo $OPENAI_API_KEY | head -c 20

# Test API connection (requires curl)
curl -H "Authorization: Bearer $OPENAI_API_KEY" https://api.openai.com/v1/models
```

### Check File Status
```bash
# List project files
ls -la

# Check transcript content
head -10 sample_meeting_transcript.txt

# Check permissions
ls -l *.py
```

### Test Components
```bash
# Test CLI without analysis
python3 cli.py --help

# Test sample creation
python3 cli.py sample

# Test demo mode
python3 demo.py

# Test basic Python imports
python3 -c "import phidata; print('phidata OK')"
python3 -c "import openai; print('openai OK')"
```

## 📞 Getting Help

### Internal Support
1. **IT Department**: For network/firewall issues
2. **Development Team**: For customization needs
3. **Project Manager**: For business requirements

### External Resources
1. **OpenAI Documentation**: https://platform.openai.com/docs
2. **Phidata Documentation**: https://docs.phidata.com
3. **Python Troubleshooting**: https://docs.python.org/3/

### Community Support
1. **GitHub Issues**: Report bugs and feature requests
2. **Stack Overflow**: Technical programming questions
3. **OpenAI Community**: API-specific questions

## 🚀 Quick Recovery

If nothing works, start fresh:

```bash
# 1. Clean install
rm -rf meeting-summarizer
mkdir meeting-summarizer
cd meeting-summarizer

# 2. Download fresh files
# (Copy the project files again)

# 3. Setup from scratch
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

# 4. Test demo mode
python3 demo.py

# 5. Configure API key
export OPENAI_API_KEY="your-key"

# 6. Test real analysis
python3 cli.py sample
python3 cli.py analyze sample_meeting_transcript.txt
```

## 📊 Success Metrics

Your system is working correctly when:
- ✅ Demo mode runs without errors
- ✅ Sample transcript is created successfully
- ✅ API key is recognized (if network allows)
- ✅ Output files are generated
- ✅ JSON and Markdown formats are valid

---
*This troubleshooting guide covers the most common issues. If you encounter a problem not listed here, please check the logs and error messages carefully.*