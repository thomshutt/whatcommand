#!/usr/bin/env python3
"""
Generate shell commands from natural language using ollama.

Usage:
    ./command "describe the command you want"
    python whatcommand.py "list all mp4 files"
"""

import subprocess
import sys
import argparse


def generate_command(prompt: str, model: str = "codellama", verbose: bool = False, timeout: int = 300) -> str:
    """Use ollama to generate a shell command from natural language."""

    system_prompt = """You are a command-line assistant. Generate ONLY the shell command that accomplishes the user's request.
Do not include explanations, quotes, markdown, or any other text. Just the raw command.
If the request is ambiguous, make a reasonable assumption and output the most common command."""

    full_prompt = f"{system_prompt}\n\nUser request: {prompt}\n\nCommand:"

    if verbose:
        print(f"[verbose] Model: {model}", file=sys.stderr)
        print(f"[verbose] Timeout: {timeout}s", file=sys.stderr)
        print(f"[verbose] Prompt:\n{full_prompt}\n", file=sys.stderr)

    try:
        result = subprocess.run(
            ["ollama", "run", model, full_prompt],
            capture_output=True,
            text=True,
            timeout=timeout
        )

        if verbose:
            print(f"[verbose] Raw output:\n{result.stdout}\n", file=sys.stderr)
            print(f"[verbose] Return code: {result.returncode}", file=sys.stderr)
            if result.stderr:
                print(f"[verbose] Stderr: {result.stderr}", file=sys.stderr)

        if result.returncode != 0:
            print(f"Error: ollama failed: {result.stderr}", file=sys.stderr)
            sys.exit(1)

        command = result.stdout.strip()

        # Strip thinking traces (e.g., "Thinking..." blocks from qwen3.5:cloud)
        # Skip this in verbose mode so user can see full output
        if not verbose and ("Thinking" in command or "...done thinking" in command):
            # Find the last occurrence of thinking-related markers and take everything after
            for marker in ["...done thinking.", "Thinking Process:", "Thought:", "<think>"]:
                if marker in command:
                    idx = command.find(marker)
                    command = command[idx + len(marker):]
            # Strip any remaining "Thinking..." lines and empty lines
            lines = command.split('\n')
            command_lines = []
            for line in lines:
                stripped = line.strip()
                if stripped and not stripped.startswith('Thinking') and not stripped.startswith('...'):
                    command_lines.append(stripped)
            command = ' '.join(command_lines)

        # Clean up common artifacts
        command = command.strip('`\'"')
        if command.startswith("bash") or command.startswith("sh"):
            command = command.split(maxsplit=1)[1] if ' ' in command else command

        return command

    except subprocess.TimeoutExpired:
        print("Error: ollama timed out", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print("Error: ollama not found. Please install ollama.", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Generate shell commands from natural language using ollama"
    )
    parser.add_argument(
        "prompt",
        nargs="+",
        help="Natural language description of the command you want"
    )
    parser.add_argument(
        "-m", "--model",
        default="minimax-m2.7:cloud",
        help="Ollama model to use (default: minimax-m2.7:cloud)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output for debugging"
    )
    parser.add_argument(
        "-t", "--timeout",
        type=int,
        default=300,
        help="Timeout in seconds (default: 300)"
    )

    args = parser.parse_args()
    prompt = " ".join(args.prompt)

    command = generate_command(prompt, args.model, args.verbose, args.timeout)
    print(command)


if __name__ == "__main__":
    main()
