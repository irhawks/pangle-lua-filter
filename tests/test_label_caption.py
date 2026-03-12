"""
Tests for label (lst-) and caption handling.

This module tests that:
1. Code blocks with caption get auto-generated lst- labels
2. Code blocks with lst- labels get auto-generated captions
3. Code blocks are wrapped in Div with proper structure
4. The wrapped structure works across different output formats
"""
from __future__ import annotations


def test_caption_generates_lst_label(quarto_project):
    """Test that a caption generates an lst- label."""
    test_qmd = """---
title: "Caption Label Test"
pantangle:
  base_dir: "./artifacts"
---

# Caption Label Test

```{.python caption="My Function"}
def hello():
    return "world"
```
"""
    (quarto_project.project_dir / "caption_label.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("caption_label.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("caption_label.md")
    # Should have a Div with #lst-My-Function id
    assert "#lst-My-Function" in output
    # Caption should be preserved
    assert "My Function" in output


def test_lst_label_generates_caption(quarto_project):
    """Test that an lst- label generates a caption."""
    test_qmd = """---
title: "Label Caption Test"
pantangle:
  base_dir: "./artifacts"
---

# Label Caption Test

``` {#lst-SumFunction .python}
def sum(a, b):
    return a + b
```
"""
    (quarto_project.project_dir / "label_caption.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("label_caption.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("label_caption.md")
    # lst-SumFunction should be preserved (case preserved)
    assert "lst-SumFunction" in output
    # Caption should be generated: "SumFunction" (case preserved, just replace hyphens)
    assert "SumFunction" in output


def test_both_label_and_caption_preserved(quarto_project):
    """Test that both existing label and caption are preserved."""
    test_qmd = """---
title: "Both Preserved Test"
pantangle:
  base_dir: "./artifacts"
---

# Both Preserved Test

``` {#lst-MyCode .python caption="Custom Caption"}
def custom():
    pass
```
"""
    (quarto_project.project_dir / "both.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("both.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("both.md")
    # Both should be preserved (case preserved)
    assert "lst-MyCode" in output
    assert "Custom Caption" in output


def test_code_wrapped_in_div_structure(quarto_project):
    """Test that lst-label is added to code block identifier."""
    test_qmd = """---
title: "Div Structure Test"
pantangle:
  base_dir: "./artifacts"
---

# Div Structure Test

```{.python caption="Calculate Sum"}
def sum(a, b):
    return a + b
```
"""
    (quarto_project.project_dir / "div_structure.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("div_structure.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("div_structure.md")
    # lst-label should be added as code block identifier
    assert '#lst-Calculate-Sum' in output
    # Caption should be preserved as attribute
    assert 'caption="Calculate Sum"' in output


def test_caption_with_special_characters(quarto_project):
    """Test caption with special characters gets safe label."""
    test_qmd = """---
title: "Special Chars Test"
pantangle:
  base_dir: "./artifacts"
---

# Special Chars Test

```{.python caption="Hello! World @2024"}
def special():
    pass
```
"""
    (quarto_project.project_dir / "special.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("special.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("special.md")
    # Special chars should be converted to hyphens, case preserved
    assert "lst-Hello-World-2024" in output
    # Original caption preserved
    assert "Hello! World @2024" in output


def test_multi_word_caption_generates_label(quarto_project):
    """Test multi-word captions generate correct labels."""
    test_qmd = """---
title: "Multi Word Test"
pantangle:
  base_dir: "./artifacts"
---

# Multi Word Test

```{.python caption="Calculate the Sum of Two Numbers"}
def sum(a, b):
    return a + b
```
"""
    (quarto_project.project_dir / "multi_word.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("multi_word.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("multi_word.md")
    # Should generate: lst-Calculate-the-Sum-of-Two-Numbers (case preserved)
    assert "lst-Calculate-the-Sum-of-Two-Numbers" in output


def test_lst_label_to_caption_conversion(quarto_project):
    """Test lst-label to caption conversion with various formats."""
    test_qmd = """---
title: "Label Conversion Test"
pantangle:
  base_dir: "./artifacts"
---

# Label Conversion Test

``` {#lst-calculating-sum .python}
def sum(a, b):
    return a + b
```
"""
    (quarto_project.project_dir / "label_conversion.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("label_conversion.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("label_conversion.md")
    # lst-calculating-sum should generate "calculating sum" as caption (hyphens to spaces, no case change)
    assert "calculating sum" in output


def test_html_output_with_labels(quarto_project):
    """Test that HTML output preserves the label structure."""
    test_qmd = """---
title: "HTML Labels Test"
pantangle:
  base_dir: "./artifacts"
---

# HTML Labels Test

```{.python caption="My Python Code"}
print("hello")
```
"""
    (quarto_project.project_dir / "html_labels.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("html_labels.qmd", output_format="html")

    assert result.returncode == 0

    output = quarto_project.read_output("html_labels.html")
    # Should have id attribute in HTML (case preserved)
    assert 'id="lst-My-Python-Code"' in output
    # Caption should be present
    assert "My Python Code" in output


def test_latex_output_with_labels(quarto_project):
    """Test that LaTeX output preserves the label structure."""
    test_qmd = """---
title: "LaTeX Labels Test"
pantangle:
  base_dir: "./artifacts"
---

# LaTeX Labels Test

```{.python caption="Algorithm Implementation"}
def algorithm():
    pass
```
"""
    (quarto_project.project_dir / "latex_labels.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("latex_labels.qmd", output_format="latex")

    assert result.returncode == 0

    output = quarto_project.read_output("latex_labels.tex")
    # Should have label reference (case preserved)
    assert "lst-Algorithm-Implementation" in output or "lst-algorithm-implementation" in output


def test_code_block_without_caption_no_label(quarto_project):
    """Test that code blocks without caption don't get lst- labels."""
    test_qmd = """---
title: "No Caption Test"
---

# No Caption Test

```{.python}
def no_caption():
    pass
```
"""
    (quarto_project.project_dir / "no_caption_no_label.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("no_caption_no_label.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("no_caption_no_label.md")
    # Should NOT have lst- label
    assert "lst-" not in output


def test_multiple_code_blocks_unique_labels(quarto_project):
    """Test that multiple code blocks get unique labels."""
    test_qmd = """---
title: "Multiple Labels Test"
pantangle:
  base_dir: "./artifacts"
---

# Multiple Labels Test

```{.python caption="First Function"}
def first():
    return 1
```

```{.python caption="Second Function"}
def second():
    return 2
```
"""
    (quarto_project.project_dir / "multiple_labels.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("multiple_labels.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("multiple_labels.md")
    # Each should have unique label (case preserved)
    assert "lst-First-Function" in output
    assert "lst-Second-Function" in output


def test_class_preserved_with_label_generation(quarto_project):
    """Test that language class is preserved when generating labels."""
    test_qmd = """---
title: "Class Preserved Test"
pantangle:
  base_dir: "./artifacts"
---

# Class Preserved Test

```{.python caption="Python Code"}
python_code()
```

```{.r caption="R Code"}
r_code()
```
"""
    (quarto_project.project_dir / "class_preserved.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("class_preserved.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("class_preserved.md")
    # Language classes should be preserved
    assert ".python" in output
    assert ".r" in output
    # Labels should be generated (case preserved)
    assert "lst-Python-Code" in output
    assert "lst-R-Code" in output


def test_eval_false_added_to_wrapped_blocks(quarto_project):
    """Test that eval=false is added even when wrapping in Div."""
    test_qmd = """---
title: "Eval False Test"
pantangle:
  base_dir: "./artifacts"
---

# Eval False Test

```{.python caption="Test Code"}
print("test")
```
"""
    (quarto_project.project_dir / "eval_false.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("eval_false.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("eval_false.md")
    # eval=false should still be added
    assert 'eval="false"' in output


def test_file_attribute_removed_with_label(quarto_project):
    """Test that file attribute is removed even when generating labels."""
    test_qmd = """---
title: "File Removed Test"
pantangle:
  base_dir: "./artifacts"
---

# File Removed Test

```{.python caption="File Test" file=true}
def file_test():
    pass
```
"""
    (quarto_project.project_dir / "file_removed.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("file_removed.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("file_removed.md")
    # file attribute should be removed
    assert 'file="true"' not in output
    # Label should be generated (case preserved)
    assert "lst-File-Test" in output
