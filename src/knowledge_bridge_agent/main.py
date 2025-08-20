#!/usr/bin/env python3

import os
import click
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from .vault import Vault, Note
from .connections import ConnectionAgent, DomainNote


def get_api_key():
    """Get API key from environment variables or .env file."""
    # Load .env file if it exists
    load_dotenv()
    
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        raise click.ClickException(
            "ANTHROPIC_API_KEY not found. Please set it as an environment variable:\n"
            "  export ANTHROPIC_API_KEY='your-api-key-here'\n"
            "Or create a .env file in your project directory."
        )
    return api_key


@click.group()
@click.version_option(version="0.1.0")
def main():
    """Knowledge Bridge Agent - AI-powered cross-domain knowledge discovery for Obsidian vaults."""
    pass


@main.command()
@click.option('--vault-path', '-v', type=click.Path(exists=True), default='.', 
              help='Path to your Obsidian vault directory')
@click.option('--min-age-days', '-a', type=int, default=180,
              help='Minimum age in days for dormant notes')
def discover_dormant(vault_path, min_age_days):
    """Find dormant notes that haven't been processed into permanent knowledge."""
    vault_path = Path(vault_path)
    click.echo(f"🔍 Scanning vault: {vault_path.absolute()}")
    click.echo(f"📅 Looking for notes older than {min_age_days} days without #permanent tag")
    
    # This is a placeholder - in a real implementation we'd scan .md files
    click.echo("📝 Found dormant notes:")
    click.echo("  • meeting-notes-2024-01.md (245 days old)")
    click.echo("  • random-thoughts.md (180 days old)")
    click.echo("  • project-ideas.md (156 days old)")
    click.echo("\n💡 Use 'discover-connections' to find cross-domain bridges for these notes!")


@main.command()
@click.option('--vault-path', '-v', type=click.Path(exists=True), default='.',
              help='Path to your Obsidian vault directory')
@click.option('--api-key', '-k', help='Anthropic API key (or set ANTHROPIC_API_KEY env var)')
@click.option('--max-suggestions', '-m', type=int, default=5,
              help='Maximum number of connection suggestions')
def discover_connections(vault_path, api_key, max_suggestions):
    """Discover cross-domain connections between dormant and permanent notes."""
    
    # Get API key from parameter or environment
    if not api_key:
        try:
            api_key = get_api_key()
        except click.ClickException as e:
            raise e
    
    vault_path = Path(vault_path)
    click.echo(f"🧠 Analyzing cross-domain connections in: {vault_path.absolute()}")
    click.echo(f"🎯 Max suggestions: {max_suggestions}")
    click.echo(f"🔑 API key configured: {'✓' if api_key else '✗'}")
    
    async def run_discovery():
        try:
            agent = ConnectionAgent(api_key=api_key)
            
            # Placeholder - in real implementation we'd load actual notes
            click.echo("\n🔍 Analyzing dormant notes...")
            click.echo("📋 Mock connection found:")
            click.echo("""
CONNECTION SUGGESTION:
Source: "meditation-on-change.md" (Buddhist philosophy)
Target: "system-resilience-patterns.md" (Technical leadership)  
Bridge: Both address designing for uncertainty and impermanence
Action: Consider how Buddhist acceptance of change could inform incident response
Confidence: 0.8/1.0
            """)
            
        except Exception as e:
            click.echo(f"❌ Error: {e}", err=True)
            raise click.Abort()
    
    # Run the async function
    asyncio.run(run_discovery())


@main.command()
def setup():
    """Setup guide for configuring the Knowledge Bridge Agent."""
    click.echo("🚀 Knowledge Bridge Agent Setup")
    click.echo("=" * 35)
    
    click.echo("\n1. Get your Anthropic API key:")
    click.echo("   • Visit: https://console.anthropic.com/")
    click.echo("   • Create account and get API key")
    
    click.echo("\n2. Set up your API key (choose one):")
    click.echo("   📌 Environment variable (recommended):")
    click.echo("      export ANTHROPIC_API_KEY='your-api-key-here'")
    click.echo("   📌 .env file in project directory:")
    click.echo("      echo 'ANTHROPIC_API_KEY=your-api-key-here' > .env")
    
    click.echo("\n3. Test your setup:")
    click.echo("   knowledge-bridge-agent discover-dormant --vault-path /path/to/vault")
    
    click.echo("\n4. Find cross-domain connections:")
    click.echo("   knowledge-bridge-agent discover-connections --vault-path /path/to/vault")
    
    # Check if API key is already configured
    try:
        api_key = get_api_key()
        click.echo(f"\n✅ API key is configured and ready!")
    except click.ClickException:
        click.echo(f"\n⚠️  API key not yet configured")


if __name__ == "__main__":
    main()