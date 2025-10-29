#!/usr/bin/env python3
"""
Enhanced CLI for Meeting Transcript Summarizer
Provides a user-friendly command-line interface with multiple options
"""

import typer
import os
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint
from main import MeetingSummarizer

app = typer.Typer(help="🎤 Meeting Transcript Summarizer")
console = Console()

@app.command()
def analyze(
    transcript_file: str = typer.Argument(..., help="Path to the transcript file"),
    output_dir: str = typer.Option("./output", "--output", "-o", help="Output directory for reports"),
    format: str = typer.Option("both", "--format", "-f", help="Output format: 'markdown', 'json', or 'both'"),
    api_key: str = typer.Option(None, "--api-key", help="OpenAI API key (or set OPENAI_API_KEY env var)")
):
    """Analyze a meeting transcript and generate summary reports."""
    
    # Validate transcript file
    if not os.path.exists(transcript_file):
        console.print(f"❌ [red]Error: Transcript file '{transcript_file}' not found[/red]")
        raise typer.Exit(1)
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Set API key if provided
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        console.print("❌ [red]OpenAI API key is required[/red]")
        console.print("   Set it using: [cyan]export OPENAI_API_KEY='your-key'[/cyan]")
        console.print("   Or use: [cyan]--api-key your-key[/cyan]")
        raise typer.Exit(1)
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            
            # Initialize summarizer
            task1 = progress.add_task("🤖 Initializing system...", total=None)
            summarizer = MeetingSummarizer()
            progress.update(task1, completed=True)
            
            # Process transcript
            task2 = progress.add_task("📖 Reading transcript file...", total=None)
            analysis = summarizer.process_transcript_file(transcript_file)
            progress.update(task2, completed=True)
            
            # Generate reports
            task3 = progress.add_task("📝 Generating summary reports...", total=None)
            
            base_name = Path(transcript_file).stem
            
            if format in ["markdown", "both"]:
                md_file = os.path.join(output_dir, f"{base_name}_summary.md")
                summarizer.generate_summary_report(analysis, md_file)
            
            if format in ["json", "both"]:
                json_file = os.path.join(output_dir, f"{base_name}_analysis.json")
                summarizer.save_json_analysis(analysis, json_file)
            
            progress.update(task3, completed=True)
        
        # Display success message
        console.print(Panel(
            f"✅ [green]Meeting analysis completed successfully![/green]\n"
            f"📁 Output saved to: [cyan]{output_dir}[/cyan]",
            title="🎉 Success",
            title_align="left"
        ))
        
        # Show brief preview
        preview_analysis(analysis)
        
    except Exception as e:
        console.print(f"❌ [red]Error: {str(e)}[/red]")
        raise typer.Exit(1)

@app.command()
def batch(
    input_dir: str = typer.Argument(..., help="Directory containing transcript files"),
    output_dir: str = typer.Option("./batch_output", "--output", "-o", help="Output directory"),
    pattern: str = typer.Option("*.txt", "--pattern", "-p", help="File pattern to match"),
    api_key: str = typer.Option(None, "--api-key", help="OpenAI API key")
):
    """Process multiple transcript files in batch mode."""
    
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
    
    # Set API key if provided
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
    
    if not os.getenv("OPENAI_API_KEY"):
        console.print("❌ [red]OpenAI API key is required[/red]")
        raise typer.Exit(1)
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    try:
        summarizer = MeetingSummarizer()
        
        with Progress(console=console) as progress:
            task = progress.add_task("🔄 Processing transcripts...", total=len(transcript_files))
            
            results = []
            for transcript_file in transcript_files:
                try:
                    analysis = summarizer.process_transcript_file(str(transcript_file))
                    
                    base_name = transcript_file.stem
                    md_file = Path(output_dir) / f"{base_name}_summary.md"
                    json_file = Path(output_dir) / f"{base_name}_analysis.json"
                    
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
    from main import create_sample_transcript
    
    sample_file = "sample_meeting_transcript.txt"
    create_sample_transcript(sample_file)
    
    console.print(Panel(
        f"✨ [green]Sample transcript created:[/green] [cyan]{sample_file}[/cyan]\n"
        f"📝 You can now run: [yellow]python cli.py analyze {sample_file}[/yellow]",
        title="📄 Sample Created",
        title_align="left"
    ))

def preview_analysis(analysis):
    """Display a preview of the analysis results."""
    
    # Extract first few lines of each section
    key_points = analysis['key_points'][:200] + "..." if len(analysis['key_points']) > 200 else analysis['key_points']
    action_items = analysis['action_items'][:200] + "..." if len(analysis['action_items']) > 200 else analysis['action_items']
    
    table = Table(title="📋 Analysis Preview")
    table.add_column("Section", style="cyan")
    table.add_column("Content", style="white")
    
    table.add_row("🎯 Key Points", key_points)
    table.add_row("✅ Action Items", action_items)
    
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