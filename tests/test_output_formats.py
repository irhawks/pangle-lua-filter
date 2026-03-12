"""
Tests for different output formats (markdown, latex, html).
"""
from __future__ import annotations


def test_markdown_output_has_summary(quarto_project):
    """Test that markdown output contains the code summary section."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="markdown")

    assert result.returncode == 0

    # Read the output file
    output = quarto_project.read_output("simple.md")
    assert "代码总结" in output
    assert "基本情况" in output


def test_markdown_artifacts_created(quarto_project):
    """Test that artifacts are created when rendering to markdown."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="markdown")

    assert result.returncode == 0
    assert quarto_project.artifact_exists("MainScript")


def test_html_output_has_summary(quarto_project, parse_html):
    """Test that HTML output contains the code summary section."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="html")

    assert result.returncode == 0

    output = quarto_project.read_output("simple.html")
    parser = parse_html(output)

    # Check for summary section
    assert parser.find_text(".//h1[contains(text(), '代码总结')]") or "代码总结" in output


def test_html_has_code_blocks(quarto_project, parse_html):
    """Test that HTML output contains code blocks."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="html")

    assert result.returncode == 0

    output = quarto_project.read_output("simple.html")
    parser = parse_html(output)

    # Should have code blocks
    assert parser.code_blocks_exist() > 0


def test_html_has_table(quarto_project, parse_html):
    """Test that HTML output contains the summary table."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="html")

    assert result.returncode == 0

    output = quarto_project.read_output("simple.html")
    parser = parse_html(output)

    # Should have a table
    assert parser.table_exists()

    # Get table rows and check content
    rows = parser.get_table_rows()
    assert len(rows) > 0
    # First row should be header
    assert any("代码段名称" in cell for cell in rows[0])


def test_html_artifacts_created(quarto_project):
    """Test that artifacts are created when rendering to HTML."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="html")

    assert result.returncode == 0
    assert quarto_project.artifact_exists("MainScript")


def test_latex_output_has_summary(quarto_project, parse_latex):
    """Test that LaTeX output contains the code summary section."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="latex")

    assert result.returncode == 0

    output = quarto_project.read_output("simple.tex")
    parser = parse_latex(output)

    # Check for summary section
    assert parser.has_section("代码总结")


def test_latex_has_table(quarto_project, parse_latex):
    """Test that LaTeX output contains the summary table."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="latex")

    assert result.returncode == 0

    output = quarto_project.read_output("simple.tex")
    parser = parse_latex(output)

    # Should have a table
    assert parser.has_table()


def test_latex_artifacts_created(quarto_project):
    """Test that artifacts are created when rendering to LaTeX."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="latex")

    assert result.returncode == 0
    assert quarto_project.artifact_exists("MainScript")


def test_gfm_output(quarto_project):
    """Test rendering to GitHub Flavored Markdown."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="gfm")

    assert result.returncode == 0
    assert quarto_project.artifact_exists("MainScript")


def test_revealjs_output(quarto_project):
    """Test rendering to Reveal.js presentation."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="revealjs")

    assert result.returncode == 0
    assert quarto_project.artifact_exists("MainScript")


def test_no_pantangle_when_no_caption(quarto_project):
    """Test that documents without captions don't create artifacts."""
    test_qmd = """---
title: "No Caption Test"
---

# No Caption Test

```{.python}
def no_caption():
    pass
```
"""
    (quarto_project.project_dir / "no_caption.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("no_caption.qmd", output_format="markdown")

    assert result.returncode == 0
    # No artifacts should be created
    artifacts = quarto_project.list_artifacts()
    assert len(artifacts) == 0


def test_custom_base_dir(quarto_project):
    """Test using a custom base directory."""
    test_qmd = """---
title: "Custom Base Dir Test"
pantangle:
  base_dir: "./my_output"
---

# Custom Base Dir Test

```{.python caption="test.py" file=true}
def test():
    pass
```
"""
    (quarto_project.project_dir / "custom_dir.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("custom_dir.qmd", output_format="markdown")

    assert result.returncode == 0
    # Check the custom directory
    custom_path = quarto_project.project_dir / "my_output" / "test.py"
    assert custom_path.exists()


def test_dependency_table_in_output(quarto_project, parse_html):
    """Test that dependency table is included in output."""
    quarto_project.copy_asset("nested_refs.qmd")
    result = quarto_project.run_quarto("nested_refs.qmd", output_format="html")

    assert result.returncode == 0

    output = quarto_project.read_output("nested_refs.html")
    # Should contain dependency relationship info
    assert "依赖关系" in output or "MiddleModule" in output


def test_empty_document(quarto_project):
    """Test handling of documents with no code blocks."""
    test_qmd = """---
title: "Empty Document"
---

# Empty Document

Just some text with no code blocks.
"""
    (quarto_project.project_dir / "empty.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("empty.qmd", output_format="markdown")

    assert result.returncode == 0
    # No artifacts should be created
    artifacts = quarto_project.list_artifacts()
    assert len(artifacts) == 0


def test_multiple_documents_same_project(quarto_project):
    """Test handling multiple documents in the same project."""
    # Create two documents
    test_qmd1 = """---
title: "Doc 1"
pantangle:
  base_dir: "./artifacts"
---

```{.python caption="common"}
def common():
    pass
```

```{.python caption="doc1.py" file=true}
<<common>>
```
"""
    test_qmd2 = """---
title: "Doc 2"
pantangle:
  base_dir: "./artifacts"
---

```{.python caption="doc2.py" file=true}
<<common>>
```
"""
    (quarto_project.project_dir / "doc1.qmd").write_text(test_qmd1)
    (quarto_project.project_dir / "doc2.qmd").write_text(test_qmd2)

    result1 = quarto_project.run_quarto("doc1.qmd", output_format="markdown")
    result2 = quarto_project.run_quarto("doc2.qmd", output_format="markdown")

    assert result1.returncode == 0
    assert result2.returncode == 0
    assert quarto_project.artifact_exists("doc1.py")
    assert quarto_project.artifact_exists("doc2.py")
