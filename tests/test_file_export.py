"""
Tests for file export functionality.
"""
from __future__ import annotations

from pathlib import Path


def test_file_export_with_file_attribute(quarto_project):
    """Test exporting code blocks using file=true attribute."""
    test_qmd = """---
title: "File Export Test"
pantangle:
  base_dir: "./artifacts"
---

# File Export Test

```{.python caption="MyScript" file=true}
def hello():
    return "world"
```
"""
    (quarto_project.project_dir / "file_attr.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("file_attr.qmd", output_format="markdown")

    assert result.returncode == 0
    assert quarto_project.artifact_exists("MyScript")


def test_file_export_with_path_prefix(quarto_project):
    """Test exporting code blocks using >path prefix in caption."""
    quarto_project.copy_asset("file_export.qmd")
    result = quarto_project.run_quarto("file_export.qmd", output_format="markdown")

    assert result.returncode == 0

    # Check that utils/logger.py was created
    assert quarto_project.artifact_exists("utils/logger.py")
    content = quarto_project.read_artifact("utils/logger.py")
    assert "def setup_logger" in content

    # Check that main.py was created
    assert quarto_project.artifact_exists("main.py")
    content = quarto_project.read_artifact("main.py")
    assert "logger = setup_logger" in content


def test_nested_directory_creation(quarto_project):
    """Test that nested directories are created automatically."""
    test_qmd = """---
title: "Nested Directory Test"
pantangle:
  base_dir: "./artifacts"
---

# Nested Directory Test

```{.python caption=">src/utils/helpers.py"}
def helper():
    pass
```
"""
    (quarto_project.project_dir / "nested.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("nested.qmd", output_format="markdown")

    assert result.returncode == 0
    assert quarto_project.artifact_exists("src/utils/helpers.py")


def test_absolute_path_export(quarto_project):
    """Test exporting to an absolute path."""
    test_qmd = """---
title: "Absolute Path Test"
pantangle:
  base_dir: "./artifacts"
---

# Absolute Path Test

```{.python caption=">/tmp/absolute_test.py"}
def absolute():
    pass
```
"""
    (quarto_project.project_dir / "absolute.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("absolute.qmd", output_format="markdown")

    assert result.returncode == 0
    # Check the absolute path was created
    assert Path("/tmp/absolute_test.py").exists()
    # Clean up
    Path("/tmp/absolute_test.py").unlink()


def test_multiple_files_same_document(quarto_project):
    """Test exporting multiple files from the same document."""
    test_qmd = """---
title: "Multiple Files Test"
pantangle:
  base_dir: "./artifacts"
---

# Multiple Files Test

```{.python caption="config.py" file=true}
DEBUG = True
```

```{.python caption="utils.py" file=true}
def util():
    pass
```

```{.python caption="main.py" file=true}
<<config.py>>
<<utils.py>>

def main():
    pass
```
"""
    (quarto_project.project_dir / "multiple.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("multiple.qmd", output_format="markdown")

    assert result.returncode == 0
    assert quarto_project.artifact_exists("config.py")
    assert quarto_project.artifact_exists("utils.py")
    assert quarto_project.artifact_exists("main.py")

    # main.py should contain content from both references
    main_content = quarto_project.read_artifact("main.py")
    assert "DEBUG = True" in main_content
    assert "def util()" in main_content


def test_file_overwrite(quarto_project):
    """Test that existing files are overwritten."""
    test_qmd = """---
title: "Overwrite Test"
pantangle:
  base_dir: "./artifacts"
---

# Overwrite Test

```{.python caption="test.py" file=true}
def version1():
    pass
```
"""
    (quarto_project.project_dir / "overwrite.qmd").write_text(test_qmd)

    # First render
    result = quarto_project.run_quarto("overwrite.qmd", output_format="markdown")
    assert result.returncode == 0
    content = quarto_project.read_artifact("test.py")
    assert "version1" in content

    # Modify and re-render
    test_qmd2 = """---
title: "Overwrite Test"
pantangle:
  base_dir: "./artifacts"
---

# Overwrite Test

```{.python caption="test.py" file=true}
def version2():
    pass
```
"""
    (quarto_project.project_dir / "overwrite.qmd").write_text(test_qmd2)
    result = quarto_project.run_quarto("overwrite.qmd", output_format="markdown")
    assert result.returncode == 0
    content = quarto_project.read_artifact("test.py")
    assert "version2" in content
    assert "version1" not in content


def test_file_not_exported_without_file_attribute(quarto_project):
    """Test that blocks without file attribute are not exported."""
    test_qmd = """---
title: "No Export Test"
pantangle:
  base_dir: "./artifacts"
---

# No Export Test

```{.python caption="Internal"}
def internal():
    pass
```

```{.python caption="Exported" file=true}
def exported():
    <<Internal>>
    pass
```
"""
    (quarto_project.project_dir / "no_export.qmd").write_text(test_qmd)
    result = quarto_project.run_quarto("no_export.qmd", output_format="markdown")

    assert result.returncode == 0
    # Only Exported should be created as a file
    assert not quarto_project.artifact_exists("Internal")
    assert quarto_project.artifact_exists("Exported")
