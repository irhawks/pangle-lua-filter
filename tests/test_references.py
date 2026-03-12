"""
Tests for code reference resolution functionality.
"""
from __future__ import annotations


def test_nested_references(quarto_project):
    """Test that nested references are resolved correctly."""
    quarto_project.copy_asset("nested_refs.qmd")
    result = quarto_project.run_quarto("nested_refs.qmd", output_format="markdown")

    assert result.returncode == 0, f"Quarto failed: {result.stderr}"

    content = quarto_project.read_artifact("TopModule")

    # All functions should be present
    assert "def base_func()" in content
    assert "def middle_func()" in content
    assert "def top_func()" in content

    # Order should be correct (base -> middle -> top)
    base_idx = content.index("def base_func()")
    middle_idx = content.index("def middle_func()")
    top_idx = content.index("def top_func()")
    assert base_idx < middle_idx < top_idx


def test_circular_references_detected(quarto_project):
    """Test that circular references are handled (no infinite loop)."""
    # Create a test with circular references
    test_qmd = """---
title: "Circular Reference Test"
pantangle:
  base_dir: "./artifacts"
---

# Circular Reference Test

```{.python caption="ModuleA"}
<<ModuleB>>
def func_a():
    pass
```

```{.python caption="ModuleB"}
<<ModuleA>>
def func_b():
    pass
```
"""
    (quarto_project.project_dir / "circular.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("circular.qmd", output_format="markdown")

    # Should complete without hanging (timeout protection)
    assert result.returncode == 0


def test_self_reference(quarto_project):
    """Test handling of self-references."""
    test_qmd = """---
title: "Self Reference Test"
pantangle:
  base_dir: "./artifacts"
---

# Self Reference Test

```{.python caption="SelfRef"}
<<SelfRef>>

def func():
    pass
```
"""
    (quarto_project.project_dir / "self.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("self.qmd", output_format="markdown")

    assert result.returncode == 0


def test_multiple_references_same_line(quarto_project):
    """Test multiple references on the same line."""
    test_qmd = """---
title: "Multiple References Test"
pantangle:
  base_dir: "./artifacts"
---

# Multiple References Test

```{.python caption="FuncA"}
def func_a():
    return "a"
```

```{.python caption="FuncB"}
def func_b():
    return "b"
```

```{.python caption="Main" file=true}
<<FuncA>>
<<FuncB>>

def main():
    return func_a() + func_b()
```
"""
    (quarto_project.project_dir / "multi.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("multi.qmd", output_format="markdown")

    assert result.returncode == 0
    content = quarto_project.read_artifact("Main")
    assert "def func_a()" in content
    assert "def func_b()" in content


def test_reference_with_whitespace(quarto_project):
    """Test that references with extra whitespace are handled."""
    test_qmd = """---
title: "Whitespace Test"
pantangle:
  base_dir: "./artifacts"
---

# Whitespace Test

```{.python caption="MyModule"}
def my_func():
    pass
```

```{.python caption="Main" file=true}
<<  MyModule  >>

print("hello")
```
"""
    (quarto_project.project_dir / "whitespace.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("whitespace.qmd", output_format="markdown")

    assert result.returncode == 0
    content = quarto_project.read_artifact("Main")
    assert "def my_func()" in content


def test_indented_references(quarto_project):
    """Test that indentation is preserved when resolving references."""
    test_qmd = """---
title: "Indentation Test"
pantangle:
  base_dir: "./artifacts"
---

# Indentation Test

```{.python caption="Helper"}
def helper():
    return "help"
```

```{.python caption="Main" file=true}
class MyClass:
    <<Helper>>

    def main(self):
        pass
```
"""
    (quarto_project.project_dir / "indent.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("indent.qmd", output_format="markdown")

    assert result.returncode == 0
    content = quarto_project.read_artifact("Main")
    # The helper function should be indented inside the class
    assert "    def helper()" in content
