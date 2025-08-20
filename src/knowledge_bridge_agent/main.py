#!/usr/bin/env python3

import click


@click.command()
@click.version_option(version="0.1.0")
def main():
    """Knowledge Bridge Agent - A CLI tool for processing knowledge."""
    click.echo("Knowledge Bridge Agent initialized!")


if __name__ == "__main__":
    main()