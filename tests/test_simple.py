"""
Basic functionality tests for Pantangle.
"""
from __future__ import annotations


def test_simple_project_setup(quarto_project):
    """Test that the project is set up correctly."""
    assert quarto_project.project_dir.exists()
    assert (quarto_project.project_dir / "_extensions").exists()
    assert (quarto_project.project_dir / "_extensions" / "pantangle").exists()


def test_simple_render_to_markdown(quarto_project):
    """Test rendering a simple document to markdown."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="markdown")

    assert result.returncode == 0, f"Quarto failed: {result.stderr}"


def test_simple_artifacts_created(quarto_project):
    """Test that artifacts are created correctly."""
    quarto_project.copy_asset("simple.qmd")
    quarto_project.run_quarto("simple.qmd", output_format="markdown")

    # Check that MainScript artifact was created
    assert quarto_project.artifact_exists("MainScript")

    content = quarto_project.read_artifact("MainScript")
    assert "import os" in content
    assert "import sys" in content
    assert "def hello" in content
    assert 'hello("World")' in content


def test_simple_preserves_newlines(quarto_project):
    """Test that newlines are preserved in the output."""
    quarto_project.copy_asset("simple.qmd")
    quarto_project.run_quarto("simple.qmd", output_format="markdown")

    content = quarto_project.read_artifact("MainScript")

    # Check that blank lines are preserved
    lines = content.split("\n")
    assert "import os" in lines
    assert "import sys" in lines
    # There should be a blank line between imports and function
    import_idx = next(i for i, line in enumerate(lines) if "import sys" in line)
    assert import_idx + 1 < len(lines)
    assert lines[import_idx + 1] == ""


def test_simple_missing_reference(quarto_project):
    """Test handling of missing references."""
    # Create a test with a missing reference
    test_qmd = """---
title: "Missing Reference Test"
pantangle:
  base_dir: "./artifacts"
---

# Missing Reference Test

```{.python caption="MainScript" file=true}
<<NonExistent>>

print("hello")
```
"""
    (quarto_project.project_dir / "missing.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("missing.qmd", output_format="markdown")

    assert result.returncode == 0

    content = quarto_project.read_artifact("MainScript")
    assert "Missing: NonExistent" in content
