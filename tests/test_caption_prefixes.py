"""
Tests for caption prefix handling.

This module tests that:
1. > prefix exports to file and strips prefix from visible caption
2. = prefix clears previous content and strips prefix from visible caption
3. + prefix appends to previous content and strips prefix from visible caption
"""
from __future__ import annotations


def test_greater_than_prefix_exports_and_strips_caption(quarto_project):
    """Test that > prefix exports to file and strips prefix from visible caption."""
    test_qmd = """---
title: "Greater Than Prefix Test"
pantangle:
  base_dir: "./artifacts"
---

# Greater Than Prefix Test

```{.python caption=">output/helper.py"}
def greet(name):
    return f"Hi, {name}!"
```
"""
    (quarto_project.project_dir / "gt_prefix.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("gt_prefix.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("gt_prefix.md")
    # Caption should be without > prefix
    assert "caption=\"output/helper.py\"" in output
    # Should NOT show > prefix in caption
    assert "caption=\">output/helper.py\"" not in output
    # lst-cap should also be without prefix
    assert 'lst-cap="output/helper.py"' in output

    # File should be exported
    artifacts = quarto_project.list_artifacts()
    assert "output/helper.py" in artifacts

    helper_content = quarto_project.read_artifact("output/helper.py")
    assert "def greet(name):" in helper_content


def test_equals_prefix_clears_and_strips_caption(quarto_project):
    """Test that = prefix clears previous content and strips prefix from visible caption."""
    test_qmd = """---
title: "Equals Prefix Test"
pantangle:
  base_dir: "./artifacts"
---

# Equals Prefix Test

```{.python caption="MyModule" file=true}
def old_function():
    return "old"
```

```{.python caption="=MyModule"}
def new_function():
    return "new"
```
"""
    (quarto_project.project_dir / "eq_prefix.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("eq_prefix.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("eq_prefix.md")
    # Caption should be without = prefix
    assert "caption=\"MyModule\"" in output
    # Should NOT show = prefix in caption
    assert "caption=\"=MyModule\"" not in output

    # File should only contain new_function (old was cleared)
    artifacts = quarto_project.list_artifacts()
    assert "MyModule" in artifacts

    module_content = quarto_project.read_artifact("MyModule")
    assert "def new_function():" in module_content
    assert "def old_function():" not in module_content


def test_plus_prefix_appends_and_strips_caption(quarto_project):
    """Test that + prefix appends to previous content and strips prefix from visible caption."""
    test_qmd = """---
title: "Plus Prefix Test"
pantangle:
  base_dir: "./artifacts"
---

# Plus Prefix Test

```{.python caption="MyModule" file=true}
def part_a():
    return "A"
```

```{.python caption="+MyModule"}
def part_b():
    return "B"
```
"""
    (quarto_project.project_dir / "plus_prefix.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("plus_prefix.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("plus_prefix.md")
    # Caption should be without + prefix
    assert "caption=\"MyModule\"" in output
    # Should NOT show + prefix in caption
    assert "caption=\"+MyModule\"" not in output

    # File should contain both functions
    artifacts = quarto_project.list_artifacts()
    assert "MyModule" in artifacts

    module_content = quarto_project.read_artifact("MyModule")
    assert "def part_a():" in module_content
    assert "def part_b():" in module_content


def test_all_prefixes_combined(quarto_project):
    """Test that all prefixes work correctly together."""
    test_qmd = """---
title: "All Prefixes Test"
pantangle:
  base_dir: "./artifacts"
---

# All Prefixes Test

```{.python caption="Helper" file=true}
def helper_v1():
    pass
```

```{.python caption="+Helper"}
def helper_v2():
    pass
```

```{.python caption="=Helper" file=true}
def helper_final():
    pass
```

```{.python caption=">output/final.py"}
def exported():
    pass
```
"""
    (quarto_project.project_dir / "all_prefixes.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("all_prefixes.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("all_prefixes.md")
    # All captions should be without prefixes
    assert "caption=\"Helper\"" in output
    assert "caption=\"output/final.py\"" in output
    # Should NOT show prefixes in captions
    assert "caption=\"+Helper\"" not in output
    assert "caption=\"=Helper\"" not in output
    assert "caption=\">output/final.py\"" not in output

    # Check that = cleared previous content
    artifacts = quarto_project.list_artifacts()
    assert "Helper" in artifacts
    assert "output/final.py" in artifacts

    helper_content = quarto_project.read_artifact("Helper")
    assert "def helper_final():" in helper_content
    assert "def helper_v1():" not in helper_content
    assert "def helper_v2():" not in helper_content


def test_html_output_with_prefix_stripped(quarto_project):
    """Test that HTML output shows caption without prefix."""
    test_qmd = """---
title: "HTML Prefix Test"
pantangle:
  base_dir: "./artifacts"
---

# HTML Prefix Test

```{.python caption=">src/utils.py"}
def util():
    pass
```
"""
    (quarto_project.project_dir / "html_prefix.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("html_prefix.qmd", output_format="html")

    assert result.returncode == 0

    output = quarto_project.read_output("html_prefix.html")
    # Caption should show without > prefix
    assert "src/utils.py" in output
    # Should have the label
    assert 'id="lst-src-utils-py"' in output
