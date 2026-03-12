"""
Tests for output format attributes handling.

This module tests that:
1. Original caption attribute is preserved in output
2. eval=false attribute is added to code blocks with captions
3. file attribute is removed from output
4. Other attributes (like echo, warning) are preserved
"""
from __future__ import annotations


def test_caption_preserved_in_markdown(quarto_project):
    """Test that caption attribute is preserved in markdown output."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("simple.md")
    # Caption should still be present
    # Pandoc formats output as: ``` {.python eval="false" caption="Name"}
    assert 'caption="ImportModules"' in output
    assert 'caption="HelloFunction"' in output
    assert 'caption="MainScript"' in output


def test_file_attribute_removed_in_markdown(quarto_project):
    """Test that file attribute is removed from markdown output."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("simple.md")
    # file=true should be removed from output
    # The original has file=true on MainScript
    # Check that file attribute is not present in code blocks
    lines = output.split("\n")
    for i, line in enumerate(lines):
        if "MainScript" in line:
            # Check the next few lines for file attribute
            context = "\n".join(lines[i:min(i+5, len(lines))])
            # file attribute should be removed
            assert 'file=' not in context or 'file="true"' not in context


def test_eval_false_added_in_markdown(quarto_project):
    """Test that eval=false is added to code blocks with captions."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("simple.md")
    # eval=false should be added to code blocks with captions
    assert 'eval="false"' in output or "eval=false" in output


def test_other_attributes_preserved(quarto_project):
    """Test that other attributes (like echo) are preserved."""
    test_qmd = """---
title: "Attributes Test"
pantangle:
  base_dir: "./artifacts"
---

# Attributes Test

```{.python caption="MyBlock" echo=true warning=false}
def my_func():
    pass
```
"""
    (quarto_project.project_dir / "attrs.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("attrs.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("attrs.md")
    # echo and warning should be preserved
    assert 'echo="true"' in output or "echo=true" in output
    assert 'warning="false"' in output or "warning=false" in output


def test_no_duplicate_processing_on_re_render(quarto_project):
    """Test that re-rendering the output doesn't cause issues."""
    # First render
    quarto_project.copy_asset("simple.qmd")
    result1 = quarto_project.run_quarto("simple.qmd", output_format="markdown")
    assert result1.returncode == 0

    # Read the output and use it as input for second render
    first_output = quarto_project.read_output("simple.md")

    # Write the output as a new qmd file
    (quarto_project.project_dir / "rerun.qmd").write_text(first_output)

    # Second render should succeed
    result2 = quarto_project.run_quarto("rerun.qmd", output_format="markdown")
    assert result2.returncode == 0

    # Check that artifacts weren't duplicated (eval=false prevents re-processing)
    artifacts = quarto_project.list_artifacts()
    # Should only have MainScript from first render
    assert "MainScript" in artifacts


def test_code_block_without_caption_unchanged(quarto_project):
    """Test that code blocks without captions are unchanged."""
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

    output = quarto_project.read_output("no_caption.md")
    # Code block should be unchanged (no eval=false added since no caption)
    assert "no_caption" in output


def test_multiple_attributes_preserved(quarto_project):
    """Test that multiple custom attributes are preserved."""
    test_qmd = """---
title: "Multiple Attrs Test"
pantangle:
  base_dir: "./artifacts"
---

# Multiple Attrs Test

```{.python caption="ComplexBlock" echo=true code-fold=true code-link=true}
import os

print("hello")
```
"""
    (quarto_project.project_dir / "multi_attrs.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("multi_attrs.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("multi_attrs.md")
    # All custom attributes should be preserved
    assert 'caption="ComplexBlock"' in output
    assert 'echo="true"' in output or "echo=true" in output
    assert 'code-fold="true"' in output or "code-fold=true" in output
    assert 'code-link="true"' in output or "code-link=true" in output


def test_class_preserved(quarto_project):
    """Test that the code block class (language) is preserved."""
    test_qmd = """---
title: "Class Test"
pantangle:
  base_dir: "./artifacts"
---

# Class Test

```{.python caption="PythonBlock"}
def python_func():
    pass
```

```{.r caption="RBlock"}
r_func <- function() {
  print("hello")
}
```
"""
    (quarto_project.project_dir / "class_test.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("class_test.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("class_test.md")
    # Language classes should be preserved
    # Pandoc formats as: ``` {#lst-id .python ...}
    assert ".python" in output
    assert ".r" in output


def test_html_output_attributes(quarto_project):
    """Test that attributes are correctly handled in HTML output."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="html")

    assert result.returncode == 0

    output = quarto_project.read_output("simple.html")
    # In HTML, caption should be in data-caption attribute
    assert 'data-caption="ImportModules"' in output or 'data-caption="HelloFunction"' in output
    # eval should be present
    assert 'data-executable="false"' in output or 'eval="false"' in output


def test_latex_output_attributes(quarto_project):
    """Test that attributes are correctly handled in LaTeX output."""
    quarto_project.copy_asset("simple.qmd")
    result = quarto_project.run_quarto("simple.qmd", output_format="latex")

    assert result.returncode == 0

    output = quarto_project.read_output("simple.tex")
    # In LaTeX, code blocks should still be present
    assert "\\begin{verbatim}" in output or "\\begin{Shaded}" in output
