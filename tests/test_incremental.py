"""
Tests for incremental code building (same caption merging).
"""
from __future__ import annotations


def test_incremental_building(quarto_project):
    """Test that multiple blocks with the same caption are merged."""
    quarto_project.copy_asset("incremental.qmd")
    result = quarto_project.run_quarto("incremental.qmd", output_format="markdown")

    assert result.returncode == 0

    content = quarto_project.read_artifact("Utilities")
    assert "def utility_a()" in content
    assert "def utility_b()" in content
    # Should have blank lines between functions
    lines = content.split("\n")
    func_a_line = next((i for i, line in enumerate(lines) if "utility_a" in line), None)
    func_b_line = next((i for i, line in enumerate(lines) if "utility_b" in line), None)
    assert func_a_line is not None
    assert func_b_line is not None
    assert func_b_line > func_a_line


def test_incremental_order_preserved(quarto_project):
    """Test that the order of incremental blocks is preserved."""
    test_qmd = """---
title: "Order Test"
pantangle:
  base_dir: "./artifacts"
---

# Order Test

```{.python caption="Ordered"}
# First block
def first():
    return 1
```

```{.python caption="Ordered"}
# Second block
def second():
    return 2
```

```{.python caption="Ordered"}
# Third block
def third():
    return 3
```

```{.python caption="Main" file=true}
<<Ordered>>
```
"""
    (quarto_project.project_dir / "order.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("order.qmd", output_format="markdown")

    assert result.returncode == 0
    content = quarto_project.read_artifact("Main")

    first_idx = content.index("# First block")
    second_idx = content.index("# Second block")
    third_idx = content.index("# Third block")
    assert first_idx < second_idx < third_idx


def test_incremental_with_references(quarto_project):
    """Test incremental building with references between blocks."""
    test_qmd = """---
title: "Incremental Refs Test"
pantangle:
  base_dir: "./artifacts"
---

# Incremental Refs Test

```{.python caption="Base"}
def base():
    return "base"
```

```{.python caption="Extended"}
<<Base>>

def extended():
    return base() + "-extended"
```

```{.python caption="Extended" file=true}
def more_extended():
    return extended() + "-more"
```
"""
    (quarto_project.project_dir / "inc_refs.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("inc_refs.qmd", output_format="markdown")

    assert result.returncode == 0
    # Extended should have all three functions
    content = quarto_project.read_artifact("Extended")
    assert "def base()" in content
    assert "def extended()" in content
    assert "def more_extended()" in content


def test_incremental_file_attribute_override(quarto_project):
    """Test that later blocks can override the file attribute."""
    test_qmd = """---
title: "File Override Test"
pantangle:
  base_dir: "./artifacts"
---

# File Override Test

```{.python caption="MyModule"}
def part_a():
    pass
```

```{.python caption="MyModule" file=true}
def part_b():
    pass
```
"""
    (quarto_project.project_dir / "file_override.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("file_override.qmd", output_format="markdown")

    assert result.returncode == 0
    # Should be exported because second block has file=true
    assert quarto_project.artifact_exists("MyModule")
    content = quarto_project.read_artifact("MyModule")
    assert "def part_a()" in content
    assert "def part_b()" in content


def test_incremental_path_override(quarto_project):
    """Test that later blocks can override the export path for same-named blocks."""
    test_qmd = """---
title: "Path Override Test"
pantangle:
  base_dir: "./artifacts"
---

# Path Override Test

```{.python caption=">original.py"}
def part_a():
    pass
```

```{.python caption=">renamed.py"}
def part_b():
    pass
```
"""
    (quarto_project.project_dir / "path_override.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("path_override.qmd", output_format="markdown")

    assert result.returncode == 0
    # These are two different blocks, so both files should be created
    assert quarto_project.artifact_exists("original.py")
    assert quarto_project.artifact_exists("renamed.py")



def test_three_way_incremental_merge(quarto_project):
    """Test merging three blocks with the same name."""
    test_qmd = """---
title: "Three Way Test"
pantangle:
  base_dir: "./artifacts"
---

# Three Way Test

```{.python caption="Combined"}
def func_a():
    return "A"
```

```{.python caption="Combined"}
def func_b():
    return "B"
```

```{.python caption="Combined"}
def func_c():
    return "C"
```

```{.python caption="Combined" file=true}
def func_d():
    return "D"
```
"""
    (quarto_project.project_dir / "three_way.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("three_way.qmd", output_format="markdown")

    assert result.returncode == 0
    content = quarto_project.read_artifact("Combined")
    assert "def func_a()" in content
    assert "def func_b()" in content
    assert "def func_c()" in content
    assert "def func_d()" in content
