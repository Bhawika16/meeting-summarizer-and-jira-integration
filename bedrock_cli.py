#!/usr/bin/env python3
"""
Enhanced CLI for Meeting Transcript Summarizer - AWS Bedrock Version
"""

import typer
import os
import boto3
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint
from bedrock_main import BedrockMeetingSummarizer

app = typer.Typer(help="🎤 Meeting Transcript Summarizer (AWS Bedrock)")
console = Console()

@app.command()
def setup_aws():
    """Setup AWS credentials and test Bedrock access."""
    console.print("🔧 [cyan]AWS Bedrock Setup Guide[/cyan]")
    console.print()
    
    # Check AWS credentials
    try:
        session = boto3.Session()
        credentials = session.get_credentials()
        
        if credentials:
            console.print("✅ [green]AWS credentials found[/green]")
            console.print(f"   Access Key: {credentials.access_key[:8]}...")
            
            # Test Bedrock access
            try:
                bedrock = boto3.client('bedrock', region_name='us-east-1')
                models = bedrock.list_foundation_models()
                console.print("✅ [green]Bedrock access confirmed[/green]")
                console.print(f"   Available models: {len(models.get('modelSummaries', []))}")
                
                # Check for Claude models
                claude_models = [m for m in models.get('modelSummaries', []) 
                               if 'claude' in m.get('modelId', '').lower()]
                if claude_models:
                    console.print(f"✅ [green]Claude models available: {len(claude_models)}[/green]")
                else:
                    console.print("⚠️  [yellow]No Claude models found - check region and access[/yellow]")
                    
            except Exception as e:
                console.print(f"❌ [red]Bedrock access failed: {str(e)}[/red]")
                console.print("   Please check your AWS permissions for Bedrock")
                
        else:
            console.print("❌ [red]No AWS credentials found[/red]")
            show_aws_setup_instructions()
            
    except Exception as e:
        console.print(f"❌ [red]AWS setup error: {str(e)}[/red]")
        show_aws_setup_instructions()

def show_aws_setup_instructions():
    """Show AWS setup instructions."""
    console.print(Panel(
        """
[yellow]AWS Credentials Setup Options:[/yellow]

1. [cyan]AWS CLI Configuration:[/cyan]
   aws configure
   
2. [cyan]Environment Variables:[/cyan]
   export AWS_ACCESS_KEY_ID=your-access-key
   export AWS_SECRET_ACCESS_KEY=your-secret-key
   export AWS_DEFAULT_REGION=us-east-1
   
3. [cyan]AWS SSO (for corporate accounts):[/cyan]
   aws sso login --profile your-profile
   export AWS_PROFILE=your-profile
   
4. [cyan]IAM Role (for EC2/Lambda):[/cyan]
   Use instance profile or execution role
   
[yellow]Required Permissions:[/yellow]
- bedrock:InvokeModel
- bedrock:ListFoundationModels
        """,
        title="🔧 AWS Setup Instructions",
        title_align="left"
    ))

@app.command()
def analyze(
    transcript_file: str = typer.Argument(..., help="Path to the transcript file"),
    output_dir: str = typer.Option("./output", "--output", "-o", help="Output directory for reports"),
    format: str = typer.Option("both", "--format", "-f", help="Output format: 'markdown', 'json', or 'both'"),
    region: str = typer.Option("us-east-1", "--region", "-r", help="AWS region for Bedrock")
):
    """Analyze a meeting transcript using AWS Bedrock."""
    
    # Validate transcript file
    if not os.path.exists(transcript_file):
        console.print(f"❌ [red]Error: Transcript file '{transcript_file}' not found[/red]")
        raise typer.Exit(1)
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            
            # Initialize summarizer
            task1 = progress.add_task("🤖 Connecting to AWS Bedrock...", total=None)
            summarizer = BedrockMeetingSummarizer(region=region)
            progress.update(task1, completed=True)
            
            # Process transcript
            task2 = progress.add_task("📖 Reading transcript file...", total=None)
            analysis = summarizer.process_transcript_file(transcript_file)
            progress.update(task2, completed=True)
            
            # Generate reports
            task3 = progress.add_task("📝 Generating summary reports...", total=None)
            
            base_name = Path(transcript_file).stem
            
            if format in ["markdown", "both"]:
                md_file = os.path.join(output_dir, f"{base_name}_bedrock_summary.md")
                summarizer.generate_summary_report(analysis, md_file)
            
            if format in ["json", "both"]:
                json_file = os.path.join(output_dir, f"{base_name}_bedrock_analysis.json")
                summarizer.save_json_analysis(analysis, json_file)
            
            progress.update(task3, completed=True)
        
        # Display success message
        console.print(Panel(
            f"✅ [green]Meeting analysis completed successfully![/green]\n"
            f"🤖 [cyan]Powered by AWS Bedrock Claude[/cyan]\n"
            f"📁 Output saved to: [cyan]{output_dir}[/cyan]",
            title="🎉 Success",
            title_align="left"
        ))
        
        # Show brief preview
        preview_analysis(analysis)
        
    except Exception as e:
        console.print(f"❌ [red]Error: {str(e)}[/red]")
        
        if "credentials" in str(e).lower() or "access" in str(e).lower():
            console.print("\n💡 [yellow]Try running: [cyan]python bedrock_cli.py setup-aws[/cyan][/yellow]")
        
        raise typer.Exit(1)

@app.command()
def batch(
    input_dir: str = typer.Argument(..., help="Directory containing transcript files"),
    output_dir: str = typer.Option("./batch_output", "--output", "-o", help="Output directory"),
    pattern: str = typer.Option("*.txt", "--pattern", "-p", help="File pattern to match"),
    region: str = typer.Option("us-east-1", "--region", "-r", help="AWS region for Bedrock")
):
    """Process multiple transcript files using AWS Bedrock."""
    
    input_path = Path(input_dir)
    if not input_path.exists():
        console.print(f"❌ [red]Input directory '{input_dir}' not found[/red]")
        raise typer.Exit(1)
    
    # Find transcript files
    transcript_files = list(input_path.glob(pattern))
    if not transcript_files:
        console.print(f"❌ [red]No files matching pattern '{pattern}' found in '{input_dir}'[/red]")
        raise typer.Exit(1)
    
    console.print(f"📁 Found {len(transcript_files)} transcript files")
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    try:
        summarizer = BedrockMeetingSummarizer(region=region)
        
        with Progress(console=console) as progress:
            task = progress.add_task("🔄 Processing transcripts with Bedrock...", total=len(transcript_files))
            
            results = []
            for transcript_file in transcript_files:
                try:
                    analysis = summarizer.process_transcript_file(str(transcript_file))
                    
                    base_name = transcript_file.stem
                    md_file = Path(output_dir) / f"{base_name}_bedrock_summary.md"
                    json_file = Path(output_dir) / f"{base_name}_bedrock_analysis.json"
                    
                    summarizer.generate_summary_report(analysis, str(md_file))
                    summarizer.save_json_analysis(analysis, str(json_file))
                    
                    results.append({"file": transcript_file.name, "status": "✅ Success"})
                    
                except Exception as e:
                    results.append({"file": transcript_file.name, "status": f"❌ Error: {str(e)}"})
                
                progress.advance(task)
        
        # Display results table
        display_batch_results(results)
        
    except Exception as e:
        console.print(f"❌ [red]Batch processing error: {str(e)}[/red]")
        raise typer.Exit(1)

@app.command()
def sample():
    """Create a sample transcript file for testing."""
    from bedrock_main import create_sample_transcript
    
    sample_file = "sample_meeting_transcript.txt"
    create_sample_transcript(sample_file)
    
    console.print(Panel(
        f"✨ [green]Sample transcript created:[/green] [cyan]{sample_file}[/cyan]\n"
        f"📝 You can now run: [yellow]python bedrock_cli.py analyze {sample_file}[/yellow]",
        title="📄 Sample Created",
        title_align="left"
    ))

@app.command()
def test_connection():
    """Test AWS Bedrock connection and model access."""
    try:
        console.print("🔍 Testing AWS Bedrock connection...")
        
        summarizer = BedrockMeetingSummarizer()
        
        # Test with a simple prompt
        test_transcript = "Meeting started. John said hello. Sarah agreed to finish the report by Friday. Meeting ended."
        
        console.print("🧪 Running test analysis...")
        analysis = summarizer.analyze_transcript(test_transcript)
        
        console.print("✅ [green]Connection test successful![/green]")
        console.print(f"🤖 Model used: [cyan]{analysis.get('model_used', 'Unknown')}[/cyan]")
        
        # Show sample output
        table = Table(title="📋 Test Analysis Results")
        table.add_column("Section", style="cyan")
        table.add_column("Sample Output", style="white")
        
        for key, value in analysis.items():
            if key not in ['timestamp', 'model_used']:
                preview = value[:100] + "..." if len(value) > 100 else value
                table.add_row(key.replace('_', ' ').title(), preview)
        
        console.print(table)
        
    except Exception as e:
        console.print(f"❌ [red]Connection test failed: {str(e)}[/red]")
        console.print("\n💡 [yellow]Try running: [cyan]python bedrock_cli.py setup-aws[/cyan][/yellow]")
        raise typer.Exit(1)

def preview_analysis(analysis):
    """Display a preview of the analysis results."""
    key_points = analysis['key_points'][:200] + "..." if len(analysis['key_points']) > 200 else analysis['key_points']
    action_items = analysis['action_items'][:200] + "..." if len(analysis['action_items']) > 200 else analysis['action_items']
    
    table = Table(title="📋 Analysis Preview")
    table.add_column("Section", style="cyan")
    table.add_column("Content", style="white")
    
    table.add_row("🎯 Key Points", key_points)
    table.add_row("✅ Action Items", action_items)
    table.add_row("🤖 Model", analysis.get('model_used', 'AWS Bedrock'))
    
    console.print(table)

def display_batch_results(results):
    """Display batch processing results in a table."""
    table = Table(title="📊 Batch Processing Results")
    table.add_column("File", style="cyan")
    table.add_column("Status", style="white")
    
    for result in results:
        table.add_row(result["file"], result["status"])
    
    console.print(table)

if __name__ == "__main__":
    app()