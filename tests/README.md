# Pantangle 测试框架

## 概述

这是 Pantangle Quarto 扩展的完整测试框架，使用 pytest 编写。

## 目录结构

```
tests/
├── __init__.py                 # 测试包初始化
├── conftest.py                 # pytest fixtures 和测试辅助类
├── pytest.ini                  # pytest 配置
├── requirements.txt            # 测试依赖
├── README.md                   # 本文档
├── test_simple.py              # 基础功能测试 (5个)
├── test_references.py          # 引用解析测试 (6个)
├── test_file_export.py         # 文件导出测试 (9个)
├── test_incremental.py         # 增量构建测试 (5个)
├── test_output_formats.py      # 输出格式测试 (15个)
├── test_output_attributes.py   # 输出属性测试 (10个)
└── assets/                     # 测试资产目录
    ├── simple.qmd              # 简单测试用例
    ├── nested_refs.qmd         # 嵌套引用测试
    ├── file_export.qmd         # 文件导出测试
    └── incremental.qmd         # 增量构建测试
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest test_simple.py -v

# 运行特定测试
pytest test_simple.py::test_simple_artifacts_created -v

# 显示详细输出
pytest -v

# 生成覆盖率报告
pytest --cov=../_extensions/pantangle --cov-report=html
```

## 测试覆盖

### 1. 基础功能 (test_simple.py)
- 项目设置验证
- Markdown 渲染
- 代码块导出
- 空行保留
- 缺失引用处理

### 2. 引用解析 (test_references.py)
- 嵌套引用解析
- 循环引用检测
- 自引用处理
- 多引用处理
- 空格处理
- 缩进保留

### 3. 文件导出 (test_file_export.py)
- `file=true` 属性导出
- `>path/to/file` 语法导出
- 嵌套目录创建
- 绝对路径导出
- 多文件导出
- 文件覆盖
- 非导出代码块处理

### 4. 增量构建 (test_incremental.py)
- 同名代码块合并
- 顺序保留
- 引用增量构建
- 文件属性覆盖
- 路径覆盖
- 三方合并

### 5. 输出格式 (test_output_formats.py)
- Markdown 输出验证
- HTML 输出验证
- LaTeX 输出验证
- GFM 输出
- Reveal.js 输出
- 自定义输出目录
- 依赖关系表生成
- 空文档处理

### 6. 输出属性 (test_output_attributes.py)
- **caption 属性保留**
- **eval=false 属性添加**
- **file 属性移除**
- **其他属性保留** (echo, warning, code-fold 等)
- **代码块 class 保留** (.python, .r 等)
- 重复渲染保护
- 无 caption 代码块不变

## 输出格式验证

Pantangle 过滤器确保：

1. **原始 caption 保留**：代码块的 caption 属性在输出中继续保留
2. **eval=false 添加**：为有 caption 的代码块添加 `eval="false"` 防止重复处理
3. **file 属性移除**：输出中的代码块不再包含 `file` 属性
4. **其他属性保留**：代码块的其他属性（如 echo、warning、code-fold 等）被完整保留
5. **语言 class 保留**：代码块的语言标识符（如 .python、.r）被保留

### 输出示例

**输入 (simple.qmd):**
````markdown
```{.python caption="MyScript" file=true}
import os

print("hello")
```
````

**输出 (simple.md):**
````markdown
``` {.python eval="false" caption="MyScript"}
import os

print("hello")
```
````

注意：
- `file=true` 已被移除
- `eval="false"` 已被添加
- `caption="MyScript"` 被保留
- `.python` class 被保留

## 辅助类

### QuartoProject
管理临时 Quarto 项目的主要类：

```python
def test_example(quarto_project):
    # 复制测试资产
    quarto_project.copy_asset("simple.qmd")

    # 运行 Quarto
    result = quarto_project.run_quarto("simple.qmd", output_format="markdown")

    # 读取输出
    output = quarto_project.read_output("simple.md")

    # 验证导出的文件
    assert quarto_project.artifact_exists("MainScript")
    content = quarto_project.read_artifact("MainScript")
```

### HTMLParser
解析 HTML 输出的辅助类：

```python
def test_html(parse_html):
    parser = parse_html(html_content)
    assert parser.table_exists()
    rows = parser.get_table_rows()
```

### LaTeXParser
解析 LaTeX 输出的辅助类：

```python
def test_latex(parse_latex):
    parser = parse_latex(latex_content)
    assert parser.has_section("代码总结")
    assert parser.has_table()
```
