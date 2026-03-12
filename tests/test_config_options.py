"""
Tests for Pantangle configuration options.

This module tests the three new configuration options:
- show_dependencies: Show dependency relationship section
- show_fragments: Show basic fragments summary
- enable_links: Enable cross-reference links in tables
"""
from __future__ import annotations


def test_show_dependencies_false(quarto_project):
    """Test that show_dependencies=false hides dependency section."""
    test_qmd = """---
title: "Dependencies Test"
pantangle:
  base_dir: "./artifacts"
  show_dependencies: false
---

# Dependencies Test

```{.python caption="ModuleA"}
def func_a():
    pass
```

```{.python caption="ModuleB" file=true}
<<ModuleA>>

def func_b():
    pass
```
"""
    (quarto_project.project_dir / "deps.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("deps.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("deps.md")
    # Should have basic summary but not dependency section
    assert "基本情况" in output
    assert "依赖关系" not in output


def test_show_fragments_false(quarto_project):
    """Test that show_fragments=false hides basic summary."""
    test_qmd = """---
title: "Fragments Test"
pantangle:
  base_dir: "./artifacts"
  show_fragments: false
---

# Fragments Test

```{.python caption="MyModule"}
def my_func():
    pass
```
"""
    (quarto_project.project_dir / "frags.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("frags.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("frags.md")
    # Should not have basic summary section
    assert "基本情况" not in output


def test_both_sections_false(quarto_project):
    """Test that both sections can be hidden."""
    test_qmd = """---
title: "Both False Test"
pantangle:
  base_dir: "./artifacts"
  show_dependencies: false
  show_fragments: false
---

# Both False Test

```{.python caption="ModuleA"}
def func_a():
    pass
```

```{.python caption="ModuleB" file=true}
<<ModuleA>>

def func_b():
    pass
```
"""
    (quarto_project.project_dir / "both_false.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("both_false.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("both_false.md")
    # Should not have any summary section
    assert "代码总结" not in output
    assert "基本情况" not in output
    assert "依赖关系" not in output


def test_enable_links_adds_link_column(quarto_project):
    """Test that enable_links=true adds link column to tables."""
    test_qmd = """---
title: "Links Test"
pantangle:
  base_dir: "./artifacts"
  enable_links: true
---

# Links Test

```{.python caption="MyModule"}
def my_func():
    pass
```
"""
    (quarto_project.project_dir / "links.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("links.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("links.md")
    # Should have link column
    assert "链接" in output
    # Should have markdown link syntax
    assert "[MyModule](#lst-MyModule)" in output


def test_enable_links_in_dependency_table(quarto_project):
    """Test that enable_links=true adds links to dependency table."""
    test_qmd = """---
title: "Dep Links Test"
pantangle:
  base_dir: "./artifacts"
  enable_links: true
---

# Dep Links Test

```{.python caption="ModuleA"}
def func_a():
    pass
```

```{.python caption="ModuleB" file=true}
<<ModuleA>>

def func_b():
    pass
```
"""
    (quarto_project.project_dir / "dep_links.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("dep_links.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("dep_links.md")
    # Should have link column in dependency table
    assert "引用" in output
    # Should have links
    assert "[ModuleA](#lst-ModuleA)" in output
    assert "[ModuleB](#lst-ModuleB)" in output


def test_enable_links_false_no_link_column(quarto_project):
    """Test that enable_links=false does not add link column."""
    test_qmd = """---
title: "No Links Test"
pantangle:
  base_dir: "./artifacts"
  enable_links: false
---

# No Links Test

```{.python caption="MyModule"}
def my_func():
    pass
```
"""
    (quarto_project.project_dir / "no_links.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("no_links.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("no_links.md")
    # Should not have link column
    assert "| 链接 |" not in output
    assert "| 引用 |" not in output
    # Should not have markdown links
    assert "[MyModule](#" not in output


def test_default_values(quarto_project):
    """Test default configuration values."""
    test_qmd = """---
title: "Default Test"
pantangle:
  base_dir: "./artifacts"
---

# Default Test

```{.python caption="ModuleA"}
def func_a():
    pass
```

```{.python caption="ModuleB" file=true}
<<ModuleA>>

def func_b():
    pass
```
"""
    (quarto_project.project_dir / "default.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("default.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("default.md")
    # Default: show_dependencies=true, show_fragments=true, enable_links=false
    assert "基本情况" in output
    assert "依赖关系" in output
    # No link column by default
    assert "| 链接 |" not in output


def test_enable_links_with_html_output(quarto_project):
    """Test enable_links with HTML output."""
    test_qmd = """---
title: "HTML Links Test"
pantangle:
  base_dir: "./artifacts"
  enable_links: true
---

# HTML Links Test

```{.python caption="MyModule"}
def my_func():
    pass
```
"""
    (quarto_project.project_dir / "html_links.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("html_links.qmd", output_format="html")

    assert result.returncode == 0

    output = quarto_project.read_output("html_links.html")
    # Should have id attribute for linking
    assert 'id="lst-MyModule"' in output


def test_all_options_combined(quarto_project):
    """Test all options combined."""
    test_qmd = """---
title: "Combined Test"
pantangle:
  base_dir: "./artifacts"
  show_dependencies: true
  show_fragments: true
  enable_links: true
---

# Combined Test

```{.python caption="Helper"}
def helper():
    pass
```

```{.python caption="Main" file=true}
<<Helper>>

def main():
    pass
```
"""
    (quarto_project.project_dir / "combined.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("combined.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("combined.md")
    # Should have both sections
    assert "基本情况" in output
    assert "依赖关系" in output
    # Should have link columns
    assert "链接" in output
    assert "引用" in output


def test_show_dependencies_true_explicitly(quarto_project):
    """Test explicit show_dependencies=true."""
    test_qmd = """---
title: "Explicit Dep Test"
pantangle:
  base_dir: "./artifacts"
  show_dependencies: true
---

# Explicit Dep Test

```{.python caption="ModuleA"}
def func_a():
    pass
```

```{.python caption="ModuleB" file=true}
<<ModuleA>>

def func_b():
    pass
```
"""
    (quarto_project.project_dir / "explicit_dep.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("explicit_dep.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("explicit_dep.md")
    assert "依赖关系" in output


def test_enable_links_with_special_characters(quarto_project):
    """Test enable_links with special characters in names."""
    test_qmd = """---
title: "Special Chars Links Test"
pantangle:
  base_dir: "./artifacts"
  enable_links: true
---

# Special Chars Links Test

```{.python caption="My-Special Module!"}
def special():
    pass
```
"""
    (quarto_project.project_dir / "special_links.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("special_links.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("special_links.md")
    # Should generate safe link (special chars are preserved in display, hyphens in URL)
    assert "[My-Special Module!](#lst-My-Special-Module)" in output


def test_enable_links_link_to_definition(quarto_project):
    """Test that links point to code block definitions."""
    test_qmd = """---
title: "Link To Def Test"
pantangle:
  base_dir: "./artifacts"
  enable_links: true
---

# Link To Def Test

```{.python caption="Calculator"}
def add(a, b):
    return a + b
```

```{.python caption="User" file=true}
<<Calculator>>

def user():
    result = add(1, 2)
```
"""
    (quarto_project.project_dir / "link_to_def.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("link_to_def.qmd", output_format="markdown")

    assert result.returncode == 0

    output = quarto_project.read_output("link_to_def.md")
    # Both blocks should have lst-label identifiers
    assert '#lst-Calculator' in output
    assert '#lst-User' in output
    # Dependency table should have links
    assert "[Calculator](#lst-Calculator)" in output
    assert "[User](#lst-User)" in output
