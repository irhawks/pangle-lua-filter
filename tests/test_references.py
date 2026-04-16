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


def test_deep_nested_references(quarto_project):
    """Test that deeply nested references (A->B->C->D) are resolved correctly."""
    test_qmd = """---
title: "Deep Nested References Test"
pantangle:
  base_dir: "./artifacts"
---

# Deep Nested References Test

```{.python caption="ModuleD"}
def func_d():
    return "D"
```

```{.python caption="ModuleC"}
<<ModuleD>>

def func_c():
    return func_d() + "-C"
```

```{.python caption="ModuleB"}
<<ModuleC>>

def func_b():
    return func_c() + "-B"
```

```{.python caption="ModuleA" file=true}
<<ModuleB>>

def func_a():
    return func_b() + "-A"
```
"""
    (quarto_project.project_dir / "deep_nested.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("deep_nested.qmd", output_format="markdown")

    assert result.returncode == 0

    content = quarto_project.read_artifact("ModuleA")

    # All functions should be present
    assert "def func_d()" in content
    assert "def func_c()" in content
    assert "def func_b()" in content
    assert "def func_a()" in content

    # Order should be correct (D -> C -> B -> A)
    d_idx = content.index("def func_d()")
    c_idx = content.index("def func_c()")
    b_idx = content.index("def func_b()")
    a_idx = content.index("def func_a()")
    assert d_idx < c_idx < b_idx < a_idx


def test_shared_fragment_referenced_from_multiple_parents(quarto_project):
    """Test that a shared fragment can be referenced from multiple parent blocks.

    Regression test: when block A references B (which contains <<common>>),
    and A also directly references <<common>>, the visited set was shared
    across the recursion, causing the second resolution of <<common>> to
    produce [[ Missing: common ]].
    """
    test_qmd = """---
title: "Shared Fragment Test"
pantangle:
  base_dir: "./artifacts"
---

# Shared Fragment Test

```{.python caption="common"}
def common_func():
    return "shared"
```

```{.python caption=">B"}
<<common>>

def func_b():
    return common_func()
```

```{.python caption=">A"}
<<B>>
<<common>>

def func_a():
    return common_func()
```
"""
    (quarto_project.project_dir / "shared_frag.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("shared_frag.qmd", output_format="markdown")

    assert result.returncode == 0

    # File B should contain common_func
    content_b = quarto_project.read_artifact("B")
    assert "def common_func()" in content_b

    # File A should contain both B's code AND common_func (no [[ Missing ]] )
    content_a = quarto_project.read_artifact("A")
    assert "def common_func()" in content_a
    assert "def func_b()" in content_a
    assert "def func_a()" in content_a
    assert "[[ Missing:" not in content_a
