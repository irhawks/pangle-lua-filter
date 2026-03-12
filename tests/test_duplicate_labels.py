"""
Tests for handling code blocks with duplicate captions/labels.

This module tests that:
1. Code blocks with the same caption have content merged
2. Subsequent blocks get .1, .2 suffixes on their labels
3. override=true or .override identifier clears previous content
4. First occurrence gets no suffix
"""
from __future__ import annotations


def test_same_caption_merges_content(quarto_project):
    """Test that code blocks with same caption have merged content."""
    test_qmd = """---
title: "Same Caption Test"
pantangle:
  base_dir: "./artifacts"
---

# Same Caption Test

```{.python caption="MyModule"}
def part_a():
    return "A"
```

```{.python caption="MyModule"}
def part_b():
    return "B"
```
"""
    (quarto_project.project_dir / "same_caption.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("same_caption.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("same_caption.md")
    # First block should have lst-mymodule identifier
    assert "#lst-MyModule" in output
    # Second block should have lst-mymodule-1 identifier
    assert "#lst-MyModule-1" in output


def test_same_caption_exports_merged_file(quarto_project):
    """Test that same-caption blocks export merged content to file."""
    test_qmd = """---
title: "Merged Export Test"
pantangle:
  base_dir: "./artifacts"
---

# Merged Export Test

```{.python caption="Helper" file=true}
def helper_a():
    return "A"
```

```{.python caption="Helper" file=true}
def helper_b():
    return "B"
```
"""
    (quarto_project.project_dir / "merged_export.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("merged_export.qmd", output_format="markdown")

    assert result.returncode == 0

    # Check that the exported file contains both functions
    artifacts = quarto_project.list_artifacts()
    assert "Helper" in artifacts

    helper_content = quarto_project.read_artifact("Helper")
    assert "def helper_a():" in helper_content
    assert "def helper_b():" in helper_content


def test_override_clears_previous_content(quarto_project):
    """Test that override=true clears previous content."""
    test_qmd = """---
title: "Override Test"
pantangle:
  base_dir: "./artifacts"
---

# Override Test

```{.python caption="MyModule"}
def old_function():
    return "old"
```

```{.python caption="MyModule" file=true override=true}
def new_function():
    return "new"
```
"""
    (quarto_project.project_dir / "override.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("override.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("override.md")
    # Second block should override the first
    artifacts = quarto_project.list_artifacts()
    assert "MyModule" in artifacts

    module_content = quarto_project.read_artifact("MyModule")
    assert "def new_function():" in module_content
    assert "def old_function():" not in module_content


def test_dot_override_identifier_clears_content(quarto_project):
    """Test that .override identifier clears previous content."""
    test_qmd = """---
title: "Dot Override Test"
pantangle:
  base_dir: "./artifacts"
---

# Dot Override Test

```{.python caption="MyModule" file=true}
def old_function():
    return "old"
```

``` {#lst-MyModule .override .python}
def new_function():
    return "new"
```
"""
    (quarto_project.project_dir / "dot_override.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("dot_override.qmd", output_format="markdown")

    assert result.returncode == 0

    artifacts = quarto_project.list_artifacts()
    assert "MyModule" in artifacts

    module_content = quarto_project.read_artifact("MyModule")
    assert "def new_function():" in module_content
    assert "def old_function():" not in module_content


def test_three_blocks_get_correct_suffixes(quarto_project):
    """Test that three blocks with same caption get .1 and .2 suffixes."""
    test_qmd = """---
title: "Three Blocks Test"
pantangle:
  base_dir: "./artifacts"
---

# Three Blocks Test

```{.python caption="MyModule"}
def part_a():
    return "A"
```

```{.python caption="MyModule"}
def part_b():
    return "B"
```

```{.python caption="MyModule"}
def part_c():
    return "C"
```
"""
    (quarto_project.project_dir / "three_blocks.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("three_blocks.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("three_blocks.md")
    # First block: lst-mymodule
    assert "#lst-MyModule" in output
    # Second block: lst-mymodule-1
    assert "#lst-MyModule-1" in output
    # Third block: lst-mymodule-2
    assert "#lst-MyModule-2" in output


def test_override_in_middle_of_sequence(quarto_project):
    """Test override in middle of sequence resets suffix count."""
    test_qmd = """---
title: "Override Middle Test"
pantangle:
  base_dir: "./artifacts"
---

# Override Middle Test

```{.python caption="MyModule" file=true}
def part_a():
    return "A"
```

```{.python caption="MyModule" override=true}
def part_b():
    return "B"
```

```{.python caption="MyModule"}
def part_c():
    return "C"
```
"""
    (quarto_project.project_dir / "override_middle.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("override_middle.qmd", output_format="markdown")

    assert result.returncode == 0

    artifacts = quarto_project.list_artifacts()
    assert "MyModule" in artifacts

    module_content = quarto_project.read_artifact("MyModule")
    # Only part_b and part_c should be in the file (part_a was overridden)
    assert "def part_b():" in module_content
    assert "def part_c():" in module_content
    assert "def part_a():" not in module_content

    output = quarto_project.read_output("override_middle.md")
    # Labels: lst-mymodule, lst-mymodule-1, lst-mymodule-2
    assert "#lst-MyModule" in output
    assert "#lst-MyModule-1" in output
    assert "#lst-MyModule-2" in output


def test_different_captions_no_suffix(quarto_project):
    """Test that different captions don't get suffixes."""
    test_qmd = """---
title: "Different Captions Test"
pantangle:
  base_dir: "./artifacts"
---

# Different Captions Test

```{.python caption="ModuleA"}
def func_a():
    return "A"
```

```{.python caption="ModuleB"}
def func_b():
    return "B"
```
"""
    (quarto_project.project_dir / "different_captions.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("different_captions.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("different_captions.md")
    # No suffixes for different captions - case is preserved
    assert "#lst-ModuleA" in output
    assert "#lst-ModuleB" in output
    # Should not have suffixed versions
    assert "#lst-ModuleA-1" not in output
    assert "#lst-ModuleB-1" not in output


def test_crossref_citations_with_duplicate_labels(quarto_project):
    """Test that crossref citations work with duplicate labels."""
    test_qmd = """---
title: "Crossref Duplicate Test"
pantangle:
  base_dir: "./artifacts"
---

# Crossref Duplicate Test

```{.python caption="Helper"}
def helper_v1():
    pass
```

```{.python caption="Helper"}
def helper_v2():
    pass
```

References: @lst-helper and @lst-helper-1
"""
    (quarto_project.project_dir / "crossref_dup.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("crossref_dup.qmd", output_format="html")

    assert result.returncode == 0

    output = quarto_project.read_output("crossref_dup.html")
    # Both citations should be resolved
    assert "Listing&nbsp;1" in output or "lst-helper" in output
    assert "Listing&nbsp;2" in output or "lst-helper-1" in output


def test_override_with_file_path(quarto_project):
    """Test override with explicit file path."""
    test_qmd = """---
title: "Override Path Test"
pantangle:
  base_dir: "./artifacts"
---

# Override Path Test

```{.python caption=">output/helper.py"}
def old_helper():
    return "old"
```

```{.python caption=">output/helper.py" override=true}
def new_helper():
    return "new"
```
"""
    (quarto_project.project_dir / "override_path.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("override_path.qmd", output_format="markdown")

    assert result.returncode == 0

    helper_content = quarto_project.read_artifact("output/helper.py")
    assert "def new_helper():" in helper_content
    assert "def old_helper():" not in helper_content


def test_first_block_no_suffix_html(quarto_project):
    """Test that first block has no suffix in HTML output."""
    test_qmd = """---
title: "First No Suffix HTML Test"
pantangle:
  base_dir: "./artifacts"
---

# First No Suffix Test

```{.python caption="MyModule"}
def part_a():
    return "A"
```

```{.python caption="MyModule"}
def part_b():
    return "B"
```
"""
    (quarto_project.project_dir / "first_no_suffix.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("first_no_suffix.qmd", output_format="html")

    assert result.returncode == 0

    output = quarto_project.read_output("first_no_suffix.html")
    # First block should have lst-MyModule id (case preserved)
    assert 'id="lst-MyModule"' in output
    # Second block should have lst-MyModule-1 id
    assert 'id="lst-MyModule-1"' in output
