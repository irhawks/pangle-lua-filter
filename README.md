# Pantangle Quarto Extension

Quarto extension for literate programming using Pantangle.

**Pure Lua implementation** - No Python dependencies required for basic functionality!

## Installation

### As a Quarto Extension

```bash
quarto add ./quarto-extension
```

Or from GitHub (when published):

```bash
quarto add yourusername/pantangle
```

## Usage

Add to your `_quarto.yml`:

```yaml
filters:
  - pantangle
```

### Configuration

```yaml
---
pantangle:
  base_dir: "./artifacts"
---
```

## Features

- **Code Splicing**: Use `<<code-name>>` syntax to include other code blocks
- **File Export**: Code blocks can be exported to files using:
  - `file=true` attribute
  - `>` prefix in caption (e.g., `>path/to/file.py`)
- **Dependency Management**: Automatically resolves code dependencies using topological sorting
- **Incremental Building**: Supports merging multiple code blocks with the same name
- **Pure Lua**: No external dependencies (networkx, pandas, etc.) required

## Syntax

### Defining Code Blocks

```markdown
```{python caption="ImportModules"}
import os
import sys
```
```

### Exporting to Files

Using `file=true`:

```markdown
```{python caption="MainScript" file=true}
<<ImportModules>>

def main():
    print("Hello")
```
```

Or using `>` prefix:

```markdown
```{python caption=">output/helper.py"}
def greet(name):
    return f"Hi, {name}!"
```
```

### Code References

```markdown
```{python caption="FullProgram"}
<<ImportModules>>
<<MainScript>>
```
```

## Example

See [example.qmd](example.qmd) for a complete working example.

## Output

After rendering, Pantangle will:

1. Collect all code blocks with captions
2. Resolve dependencies using `<<name>>` references
3. Export marked code blocks to files
4. Add a summary section to the document showing:
   - Basic information (code block names and file paths)
   - Dependency relationships

## License

MIT License - see [LICENSE](../LICENSE) file for details.
