"""
Pytest configuration and fixtures for Pantangle tests.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Literal

import pytest
from lxml import etree


# Output format types
OutputFormat = Literal["markdown", "latex", "html", "pdf"]


class QuartoProject:
    """Helper class to manage a temporary Quarto project for testing."""

    def __init__(self, tests_dir: Path, extension_dir: Path, temp_dir: Path):
        self.tests_dir = tests_dir
        self.extension_dir = extension_dir
        self.temp_dir = temp_dir
        self.project_dir = temp_dir / "project"

    def setup(self) -> Path:
        """Set up the temporary project directory."""
        self.project_dir.mkdir(parents=True, exist_ok=True)

        # Copy extension directory
        if self.extension_dir.exists():
            shutil.copytree(self.extension_dir, self.project_dir / "_extensions")

        # Create _quarto.yml to explicitly enable the filter
        quarto_yml = self.project_dir / "_quarto.yml"
        quarto_yml.write_text("""project:
  type: default

filters:
  - _extensions/pantangle/pantangle.lua

metadata:
  use-listings: true
""")

        # Return project directory
        return self.project_dir

    def copy_asset(self, asset_name: str, target_name: str | None = None) -> Path:
        """Copy a test asset to the project directory."""
        target_name = target_name or asset_name
        src = self.tests_dir / "assets" / asset_name
        dst = self.project_dir / target_name
        shutil.copy(src, dst)
        return dst

    def run_quarto(
        self,
        input_file: str,
        output_format: OutputFormat = "markdown",
        **kwargs,
    ) -> subprocess.CompletedProcess[str]:
        """Run Quarto on the specified input file."""
        input_path = self.project_dir / input_file

        cmd = ["quarto", "render", str(input_path)]
        if output_format:
            cmd.extend(["--to", output_format])

        result = subprocess.run(
            cmd,
            cwd=self.project_dir,
            capture_output=True,
            text=True,
            **kwargs,
        )
        return result

    def read_output(self, output_file: str) -> str:
        """Read the contents of an output file."""
        path = self.project_dir / output_file
        return path.read_text()

    def read_artifact(self, artifact_path: str) -> str:
        """Read the contents of an artifact file."""
        # Handle paths like "output/helper.py" or "MainScript"
        path = self.project_dir / "artifacts" / artifact_path
        return path.read_text()

    def artifact_exists(self, artifact_path: str) -> bool:
        """Check if an artifact file exists."""
        path = self.project_dir / "artifacts" / artifact_path
        return path.exists()

    def list_artifacts(self) -> list[str]:
        """List all artifact files relative to the artifacts directory."""
        artifacts_dir = self.project_dir / "artifacts"
        if not artifacts_dir.exists():
            return []
        return [
            str(p.relative_to(artifacts_dir))
            for p in artifacts_dir.rglob("*")
            if p.is_file()
        ]

    def cleanup(self):
        """Clean up the temporary directory."""
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)


@pytest.fixture
def tests_dir() -> Path:
    """Get the tests directory."""
    return Path(__file__).parent


@pytest.fixture
def extension_dir(tests_dir: Path) -> Path:
    """Get the extension directory."""
    return tests_dir.parent / "_extensions"


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory(prefix="pantangle_test_") as td:
        yield Path(td)


@pytest.fixture
def quarto_project(tests_dir: Path, extension_dir: Path, temp_dir: Path):
    """Create a temporary Quarto project for testing."""
    project = QuartoProject(tests_dir, extension_dir, temp_dir)
    project.setup()
    yield project
    project.cleanup()


class HTMLParser:
    """Helper class to parse HTML output."""

    def __init__(self, html_content: str):
        self.tree = etree.HTML(html_content)

    def find_text(self, xpath: str) -> str | None:
        """Find text content matching the XPath."""
        elements = self.tree.xpath(xpath)
        if elements:
            return elements[0].text or ""
        return None

    def find_elements(self, xpath: str) -> list[str]:
        """Find all elements matching the XPath."""
        elements = self.tree.xpath(xpath)
        return [etree.tostring(e, encoding="unicode") for e in elements]

    def table_exists(self) -> bool:
        """Check if the document contains a table."""
        return bool(self.tree.xpath("//table"))

    def get_table_rows(self) -> list[list[str]]:
        """Get all rows from the first table."""
        rows = []
        for tr in self.tree.xpath("//table//tr"):
            cells = [td.text or "" for td in tr.xpath(".//td|.//th")]
            rows.append(cells)
        return rows

    def code_blocks_exist(self) -> int:
        """Count the number of code blocks in the document."""
        return len(self.tree.xpath("//pre//code"))


class LaTeXParser:
    """Helper class to parse LaTeX output."""

    def __init__(self, latex_content: str):
        self.content = latex_content

    def has_section(self, title: str) -> bool:
        """Check if the document contains a section with the given title."""
        return f"\\section{{{title}}}" in self.content or f"\\subsection{{{title}}}" in self.content

    def has_table(self) -> bool:
        """Check if the document contains a table."""
        return "\\begin{tabular}" in self.content or "\\begin{longtable}" in self.content

    def code_blocks_exist(self) -> int:
        """Count the number of code blocks in the document."""
        return self.content.count("\\begin{verbatim}")


@pytest.fixture
def parse_html():
    """Factory function to create HTMLParser instances."""
    def factory(html_content: str) -> HTMLParser:
        return HTMLParser(html_content)
    return factory


@pytest.fixture
def parse_latex():
    """Factory function to create LaTeXParser instances."""
    def factory(latex_content: str) -> LaTeXParser:
        return LaTeXParser(latex_content)
    return factory
