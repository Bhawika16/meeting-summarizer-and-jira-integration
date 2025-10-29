#!/usr/bin/env python3
"""
AWS Bedrock Configuration Helper
Helps set up AWS credentials for the Meeting Summarizer
"""

import os
import boto3
import json
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm

console = Console()

def setup_aws_credentials():
    """Interactive AWS credentials setup."""
    
    console.print("🔧 [cyan]AWS Bedrock Configuration Helper[/cyan]")
    console.print()
    
    # Check current AWS configuration
    try:
        session = boto3.Session()
        credentials = session.get_credentials()
        
        if credentials:
            console.print("✅ [green]Existing AWS credentials found[/green]")
            
            # Show current identity
            try:
                sts = boto3.client('sts')
                identity = sts.get_caller_identity()
                
                table = Table(title="Current AWS Identity")
                table.add_column("Property", style="cyan")
                table.add_column("Value", style="white")
                
                table.add_row("Account ID", identity.get('Account', 'Unknown'))
                table.add_row("User/Role ARN", identity.get('Arn', 'Unknown'))
                table.add_row("User ID", identity.get('UserId', 'Unknown'))
                
                console.print(table)
                
                if Confirm.ask("Do you want to test Bedrock access with current credentials?"):
                    test_bedrock_access()
                    return
                    
            except Exception as e:
                console.print(f"⚠️  [yellow]Could not get identity: {str(e)}[/yellow]")
        else:
            console.print("❌ [red]No AWS credentials found[/red]")
            
    except Exception as e:
        console.print(f"❌ [red]AWS configuration error: {str(e)}[/red]")
    
    console.print()
    console.print("🎯 [cyan]Choose your AWS setup method:[/cyan]")
    console.print()
    console.print("1. 🏢 AWS SSO (Corporate/Data Science Role)")
    console.print("2. 🔑 Access Key & Secret Key")
    console.print("3. 📋 Environment Variables")
    console.print("4. 🧪 Test Current Setup")
    
    choice = Prompt.ask("Select option", choices=["1", "2", "3", "4"], default="1")
    
    if choice == "1":
        setup_sso()
    elif choice == "2":
        setup_access_keys()
    elif choice == "3":
        setup_environment_variables()
    elif choice == "4":
        test_bedrock_access()

def setup_sso():
    """Setup AWS SSO."""
    console.print("🏢 [cyan]AWS SSO Setup[/cyan]")
    console.print()
    
    console.print("📋 Step-by-step SSO setup:")
    console.print()
    console.print("1. Configure SSO profile:")
    console.print("   [yellow]aws configure sso[/yellow]")
    console.print()
    console.print("2. Login to SSO:")
    console.print("   [yellow]aws sso login --profile your-data-science-profile[/yellow]")
    console.print()
    console.print("3. Set the active profile:")
    console.print("   [yellow]export AWS_PROFILE=your-data-science-profile[/yellow]")
    console.print()
    
    if Confirm.ask("Have you completed the SSO setup?"):
        profile_name = Prompt.ask("What is your SSO profile name?", default="data-science")
        
        # Set the profile
        os.environ['AWS_PROFILE'] = profile_name
        console.print(f"✅ Set AWS_PROFILE to: [cyan]{profile_name}[/cyan]")
        
        # Test the setup
        test_bedrock_access()

def setup_access_keys():
    """Setup with access keys."""
    console.print("🔑 [cyan]Access Key Setup[/cyan]")
    console.print()
    
    # Get credentials from user input
    access_key = Prompt.ask("Enter your AWS Access Key ID")
    secret_key = Prompt.ask("Enter your AWS Secret Access Key", password=True)
    region = Prompt.ask("Enter your default region", default="us-east-1")
    
    # Set environment variables
    os.environ['AWS_ACCESS_KEY_ID'] = access_key
    os.environ['AWS_SECRET_ACCESS_KEY'] = secret_key
    os.environ['AWS_DEFAULT_REGION'] = region
    
    console.print("✅ [green]AWS credentials set in environment[/green]")
    
    # Test the setup
    test_bedrock_access()

def setup_environment_variables():
    """Setup using environment variables."""
    console.print("📋 [cyan]Environment Variables Setup[/cyan]")
    console.print()
    
    console.print("Add these to your shell profile (~/.zshrc or ~/.bashrc):")
    console.print()
    console.print("[yellow]export AWS_ACCESS_KEY_ID=your-access-key[/yellow]")
    console.print("[yellow]export AWS_SECRET_ACCESS_KEY=your-secret-key[/yellow]")
    console.print("[yellow]export AWS_DEFAULT_REGION=us-east-1[/yellow]")
    console.print()
    console.print("Or for SSO:")
    console.print("[yellow]export AWS_PROFILE=your-sso-profile[/yellow]")
    console.print()
    
    if Confirm.ask("Have you set the environment variables?"):
        test_bedrock_access()

def test_bedrock_access():
    """Test AWS Bedrock access."""
    console.print("🧪 [cyan]Testing AWS Bedrock Access[/cyan]")
    console.print()
    
    try:
        # Test basic AWS access
        sts = boto3.client('sts')
        identity = sts.get_caller_identity()
        console.print("✅ [green]AWS authentication successful[/green]")
        console.print(f"   Account: [cyan]{identity.get('Account')}[/cyan]")
        
        # Test Bedrock access
        bedrock = boto3.client('bedrock', region_name='us-east-1')
        
        try:
            models = bedrock.list_foundation_models()
            console.print("✅ [green]Bedrock access confirmed[/green]")
            
            # Check for Claude models
            model_summaries = models.get('modelSummaries', [])
            claude_models = [m for m in model_summaries if 'claude' in m.get('modelId', '').lower()]
            
            if claude_models:
                console.print(f"✅ [green]Claude models available: {len(claude_models)}[/green]")
                
                # Show available Claude models
                table = Table(title="Available Claude Models")
                table.add_column("Model ID", style="cyan")
                table.add_column("Provider", style="white")
                
                for model in claude_models[:5]:  # Show first 5 models
                    table.add_row(
                        model.get('modelId', 'Unknown'),
                        model.get('providerName', 'Unknown')
                    )
                
                console.print(table)
                
                # Test model invocation
                if Confirm.ask("Do you want to test model invocation?"):
                    test_model_invocation()
                    
            else:
                console.print("⚠️  [yellow]No Claude models found[/yellow]")
                console.print("   This might be due to region or access permissions")
                
        except Exception as e:
            console.print(f"❌ [red]Bedrock access failed: {str(e)}[/red]")
            console.print("   Please check your Bedrock permissions")
            
    except Exception as e:
        console.print(f"❌ [red]AWS access failed: {str(e)}[/red]")
        console.print("   Please check your AWS credentials")

def test_model_invocation():
    """Test actual model invocation."""
    console.print("🚀 [cyan]Testing Model Invocation[/cyan]")
    
    try:
        from bedrock_main import BedrockMeetingSummarizer
        
        summarizer = BedrockMeetingSummarizer()
        
        # Simple test transcript
        test_transcript = """
        Team Meeting - Test
        John: Let's start the meeting.
        Sarah: I'll finish the report by Friday.
        Mike: I'll help with testing.
        Meeting ended.
        """
        
        console.print("🔄 Running test analysis...")
        result = summarizer.analyze_transcript(test_transcript)
        
        console.print("✅ [green]Model invocation successful![/green]")
        console.print(f"🤖 Model used: [cyan]{result.get('model_used')}[/cyan]")
        
        # Show sample output
        console.print(Panel(
            f"[yellow]Sample Key Points:[/yellow]\n{result['key_points'][:200]}...\n\n"
            f"[yellow]Sample Action Items:[/yellow]\n{result['action_items'][:200]}...",
            title="🎯 Test Results"
        ))
        
        console.print("\n🎉 [green]Setup completed successfully![/green]")
        console.print("You can now use the meeting summarizer with:")
        console.print("   [cyan]python bedrock_cli.py analyze sample_meeting_transcript.txt[/cyan]")
        
    except Exception as e:
        console.print(f"❌ [red]Model invocation failed: {str(e)}[/red]")
        console.print("   The credentials work but model access may need additional permissions")

if __name__ == "__main__":
    setup_aws_credentials()