# whatcommand

Generate shell commands from natural language using ollama.

## Usage

```bash
$ ./whatcommand "ffmpeg remove the audio track"
ffmpeg -i input.mp4 -c:v copy -an output.mp4
```

## Options

- `-m, --model` - Ollama model to use (default: minimax-m2.7:cloud)
- `-v, --verbose` - Enable verbose output for debugging
- `-t, --timeout` - Timeout in seconds (default: 300)

## Examples

```bash
# Basic usage
$ ./whatcommand "show me all running docker containers"
docker ps

$ ./whatcommand "create a zip archive of the src folder"
zip -r src.zip src/
```

## Requirements

- [ollama](https://ollama.ai/) must be installed and running
