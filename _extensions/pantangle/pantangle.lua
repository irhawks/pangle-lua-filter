-- Pantangle: Literate Programming Filter for Quarto
-- Single-file version - all modules combined

-------------------------------------------------------------------------------
-- Configuration
-------------------------------------------------------------------------------

local config = {
  bmark = "<<",
  emark = ">>",
  base_dir = "./artifacts",
}

local code_blocks = {}
local dependencies = {}
local _pantangle_processed = false

-------------------------------------------------------------------------------
-- Utility Functions
-------------------------------------------------------------------------------

local function table_keys(tbl)
  local keys = {}
  for k, _ in pairs(tbl) do
    table.insert(keys, k)
  end
  return keys
end

local function parse_caption(caption)
  if not caption or caption == "" then
    return {name = caption, file = false, path = nil}
  end

  local first = string.sub(caption, 1, 1)
  local rest = string.sub(caption, 2)

  if first == ">" then
    return {name = rest, file = true, path = rest}
  elseif first == "=" then
    return {name = rest, file = false, path = nil}
  else
    return {name = caption, file = false, path = nil}
  end
end

local function to_bool(val)
  if val == nil then return false end
  if type(val) == "boolean" then return val end
  if type(val) == "string" then
    local u = string.upper(val)
    return u ~= "FALSE" and u ~= "F" and u ~= "NO" and u ~= "N"
  end
  return true
end

-------------------------------------------------------------------------------
-- Collection
-------------------------------------------------------------------------------

local function collect_process_block(block)
  if _pantangle_processed then return end

  local caption = block.attributes.caption
  if not caption or caption == "" then
    return
  end

  local attrs = parse_caption(caption)
  local name = attrs.name
  local is_file = attrs.file or to_bool(block.attributes.file)
  local path = is_file and (attrs.path or name) or nil

  if code_blocks[name] then
    code_blocks[name].text = code_blocks[name].text .. "\n\n" .. block.text
    if path then
      code_blocks[name].path = path
    end
  else
    code_blocks[name] = {
      name = name,
      text = block.text,
      path = path
    }
  end

  block.attributes.file = nil
end

-------------------------------------------------------------------------------
-- Dependency Resolution
-------------------------------------------------------------------------------

local function find_references(text)
  local refs = {}
  if not text then return refs end

  for line in string.gmatch(text, "[^\n]+") do
    local pattern = config.bmark .. "%s*([^%]" .. config.emark .. "]+)" .. "%s*" .. config.emark
    local ref_name = string.match(line, pattern)

    if ref_name then
      ref_name = string.gsub(ref_name, "^%s+", "")
      ref_name = string.gsub(ref_name, "%s+$", "")
      if ref_name ~= "" then
        table.insert(refs, ref_name)
      end
    end
  end

  return refs
end

local function build_dependencies()
  for name, block in pairs(code_blocks) do
    dependencies[name] = find_references(block.text)
  end
end

local function topological_sort()
  local in_degree = {}
  local adj_list = {}

  for name, _ in pairs(code_blocks) do
    in_degree[name] = 0
    adj_list[name] = {}
  end

  for name, deps in pairs(dependencies) do
    for _, dep in pairs(deps) do
      if code_blocks[dep] then
        table.insert(adj_list[dep], name)
        in_degree[name] = in_degree[name] + 1
      end
    end
  end

  local queue = {}
  for name, degree in pairs(in_degree) do
    if degree == 0 then
      table.insert(queue, name)
    end
  end

  local sorted = {}
  while #queue > 0 do
    local node = table.remove(queue, 1)
    table.insert(sorted, node)

    for _, neighbor in pairs(adj_list[node]) do
      in_degree[neighbor] = in_degree[neighbor] - 1
      if in_degree[neighbor] == 0 then
        table.insert(queue, neighbor)
      end
    end
  end

  return sorted
end

local function resolve_code(name, visited)
  visited = visited or {}

  if visited[name] then
    return nil
  end
  visited[name] = true

  local block = code_blocks[name]
  if not block then
    return nil
  end

  local lines = {}

  -- Process each line including empty lines
  -- Split by \n, then iterate to preserve empty lines
  local line_count = 0
  for line in string.gmatch(block.text, "[^\n]*") do
    line_count = line_count + 1
    local pattern = config.bmark .. "%s*([^%]" .. config.emark .. "]+)" .. "%s*" .. config.emark
    local ref_name = string.match(line, pattern)

    if ref_name then
      ref_name = string.gsub(ref_name, "^%s+", "")
      ref_name = string.gsub(ref_name, "%s+$", "")

      local ref_text = resolve_code(ref_name, visited)
      if ref_text then
        local indent = string.match(line, "^(%s*)") or ""

        -- Process each line of referenced text
        local ref_line_count = 0
        for ref_line in string.gmatch(ref_text, "[^\n]*") do
          ref_line_count = ref_line_count + 1
          if ref_line ~= "" then  -- Only add non-empty lines with indentation
            table.insert(lines, indent .. ref_line)
          else
            -- Preserve empty lines from referenced code
            table.insert(lines, "")
          end
        end
      else
        table.insert(lines, "-- [[ Missing: " .. ref_name .. " ]]")
      end
    else
      -- Keep original line (including empty lines)
      table.insert(lines, line)
    end
  end

  return table.concat(lines, "\n")
end

local function resolve_all()
  local sorted = topological_sort()
  local result = {}

  for _, name in ipairs(sorted) do
    result[name] = {
      name = name,
      text = resolve_code(name) or code_blocks[name].text,
      path = code_blocks[name].path
    }
  end

  return result
end

-------------------------------------------------------------------------------
-- Export
-------------------------------------------------------------------------------

local function export_code_blocks(blocks, base_dir)
  base_dir = base_dir or config.base_dir

  for _, block in pairs(blocks) do
    if block.path and block.text then
      local full_path = block.path

      if not string.match(full_path, "^/") then
        full_path = base_dir .. "/" .. full_path
      end

      local dir = string.match(full_path, "^(.*)/")
      if dir then
        os.execute("mkdir -p '" .. dir .. "' 2>/dev/null")
      end

      local file = io.open(full_path, "w")
      if file then
        file:write(block.text)
        file:close()
      end
    end
  end
end

-------------------------------------------------------------------------------
-- Summary
-------------------------------------------------------------------------------

local function generate_summary_table(blocks)
  local lines = {
    "| 代码段名称 | 文件路径 |",
    "|-----------|----------|"
  }

  local sorted_names = table_keys(blocks)
  table.sort(sorted_names)

  for _, name in ipairs(sorted_names) do
    local block = blocks[name]
    local path = block.path or "-"
    table.insert(lines, "| " .. name .. " | " .. path .. " |")
  end

  return table.concat(lines, "\n")
end

local function generate_dependency_table()
  local lines = {
    "| 代码段名称 | 依赖的模块 | 是否已定义 |",
    "|-----------|-----------|-----------|"
  }

  local sorted_names = table_keys(dependencies)
  table.sort(sorted_names)

  local has_deps = false
  for _, name in ipairs(sorted_names) do
    local deps = dependencies[name]
    if #deps > 0 then
      has_deps = true
      for _, dep in ipairs(deps) do
        local defined = code_blocks[dep] and "✓" or "✗"
        table.insert(lines, "| " .. name .. " | " .. dep .. " | " .. defined .. " |")
      end
    end
  end

  if not has_deps then
    return nil
  end

  return table.concat(lines, "\n")
end

-------------------------------------------------------------------------------
-- Filter Entry Points
-------------------------------------------------------------------------------

function CodeBlock(block)
  if _pantangle_processed then return nil end

  -- Initialize on first call
  if not next(code_blocks) then
    code_blocks = {}
    dependencies = {}
  end

  collect_process_block(block)
  return nil
end

function Meta(meta)
  if meta and meta.pantangle and meta.pantangle.base_dir then
    local dir = pandoc.utils.stringify(meta.pantangle.base_dir)
    if dir and dir ~= "" then
      config.base_dir = dir
    end
  end

  -- Don't reset here - reset at first CodeBlock call instead
  if not _pantangle_processed then
    _pantangle_processed = false  -- Reset for new document
  end

  return meta
end

function Pandoc(doc)
  if _pantangle_processed then
    return doc
  end

  if not next(code_blocks) then
    return doc
  end

  build_dependencies()

  local resolved_blocks = resolve_all()

  export_code_blocks(resolved_blocks, config.base_dir)

  local summary_blocks = {}

  table.insert(summary_blocks, pandoc.Header(1, "代码总结"))
  table.insert(summary_blocks, pandoc.Header(2, "基本情况"))

  local summary_table = generate_summary_table(resolved_blocks)
  for _, block in ipairs(pandoc.read(summary_table, "markdown").blocks) do
    table.insert(summary_blocks, block)
  end

  local dep_table = generate_dependency_table()
  if dep_table then
    table.insert(summary_blocks, pandoc.Header(2, "依赖关系"))
    for _, block in ipairs(pandoc.read(dep_table, "markdown").blocks) do
      table.insert(summary_blocks, block)
    end
  end

  for _, block in ipairs(summary_blocks) do
    table.insert(doc.blocks, block)
  end

  _pantangle_processed = true

  return doc
end
