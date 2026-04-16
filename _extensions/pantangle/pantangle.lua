-- Pantangle: Literate Programming Filter for Quarto
-- Single-file version - all modules combined

-------------------------------------------------------------------------------
-- Configuration
-------------------------------------------------------------------------------

local config = {
  bmark = "<<",
  emark = ">>",
  base_dir = "./artifacts",
  show_dependencies = true,  -- Show dependency relationship section
  show_fragments = true,      -- Show basic fragments summary
  enable_links = false,       -- Enable cross-reference links
}

local code_blocks = {}
local dependencies = {}
local block_positions = {}    -- Track position of each code block
local caption_occurrences = {} -- Track how many times each caption appears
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
    return {name = caption, file = false, path = nil, display_caption = caption, override = false}
  end

  local first = string.sub(caption, 1, 1)
  local rest = string.sub(caption, 2)

  if first == ">" then
    return {name = rest, file = true, path = rest, display_caption = rest, override = false}
  elseif first == "=" then
    return {name = rest, file = false, path = nil, display_caption = rest, override = true}
  elseif first == "+" then
    return {name = rest, file = false, path = nil, display_caption = rest, override = false}
  else
    return {name = caption, file = false, path = nil, display_caption = caption, override = false}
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
-- Label and Caption Handling for Code References
-------------------------------------------------------------------------------

-- Convert string to safe identifier for HTML
-- Preserves case and Chinese characters, converts special characters to hyphens
local function to_safe_id(str)
  -- Build a translation table for characters to keep
  local keep_chars = {}
  for i = 48, 57 do table.insert(keep_chars, string.char(i)) end  -- 0-9
  for i = 65, 90 do table.insert(keep_chars, string.char(i)) end  -- A-Z
  for i = 97, 122 do table.insert(keep_chars, string.char(i)) end  -- a-z
  for i = 128, 255 do table.insert(keep_chars, string.char(i)) end -- Non-ASCII (Chinese, etc.)

  local keep_set = {}
  for _, c in ipairs(keep_chars) do
    keep_set[c] = true
  end

  -- Build result string
  local result = {}
  for i = 1, #str do
    local c = string.sub(str, i, i)
    if keep_set[c] then
      table.insert(result, c)
    else
      table.insert(result, "-")
    end
  end

  str = table.concat(result)

  -- Remove leading/trailing hyphens
  str = string.gsub(str, "^-", "")
  str = string.gsub(str, "-$", "")
  -- Collapse multiple hyphens into one
  str = string.gsub(str, "-+", "-")
  return str
end

-- Generate lst- label from caption (for Quarto crossref compatibility)
local function caption_to_lst_label(caption)
  if not caption or caption == "" then
    return nil
  end
  return "lst-" .. to_safe_id(caption)
end

-- Generate caption from lst- label
local function lst_label_to_caption(label)
  if not label or not string.match(label, "^lst%-") then
    return nil
  end
  -- Remove lst- prefix
  local rest = string.sub(label, 5)
  -- Replace hyphens with spaces (preserve original case)
  rest = string.gsub(rest, "-", " ")
  return rest
end

-- Check if identifier is lst- prefixed
local function is_lst_label(identifier)
  return identifier and string.match(identifier, "^lst%-")
end

-------------------------------------------------------------------------------
-- Collection
-------------------------------------------------------------------------------

local function collect_process_block(block)
  if _pantangle_processed then return end

  local caption = block.attributes.caption
  local lst_identifier = block.attr.identifier or ""

  -- Determine the block name from caption or lst- identifier
  local raw_name = nil
  local is_file = to_bool(block.attributes.file)
  local path = nil
  local parsed_caption = nil

  if caption and caption ~= "" then
    parsed_caption = parse_caption(caption)
    raw_name = parsed_caption.name
    is_file = parsed_caption.file or is_file
    path = is_file and (parsed_caption.path or raw_name) or nil
  elseif is_lst_label(lst_identifier) then
    -- Extract name from lst- identifier (e.g., "lst-mymodule" -> "mymodule")
    raw_name = string.sub(lst_identifier, 5)  -- Remove "lst-" prefix
    raw_name = string.gsub(raw_name, "-%d+$", "")  -- Remove suffix like "-1", "-2"
  end

  if not raw_name then
    return
  end

  -- Helper function to find existing block by name (case-insensitive)
  local function find_existing_block(name_to_find)
    -- Try exact match first
    if code_blocks[name_to_find] then
      return name_to_find
    end
    -- Try case-insensitive match (for lst- identifier to find caption-based blocks)
    local name_lower = string.lower(name_to_find)
    for existing_name, _ in pairs(code_blocks) do
      if string.lower(existing_name) == name_lower then
        return existing_name
      end
    end
    return nil
  end

  -- Check for override: attribute, .override class, or = prefix in caption
  local has_override = to_bool(block.attributes.override)
  if parsed_caption and parsed_caption.override then
    has_override = true
  end
  local classes = block.attr.classes or {}
  for _, class in ipairs(classes) do
    if class == "override" then
      has_override = true
      break
    end
  end

  local existing_key = find_existing_block(raw_name)

  if existing_key and has_override then
    -- Override: replace existing content with new content
    -- Preserve path from existing block if override doesn't specify one
    local override_path = path or code_blocks[existing_key].path
    code_blocks[existing_key] = {
      name = existing_key,
      text = block.text,
      path = override_path,
      overridden = true
    }
  elseif existing_key then
    -- Append content to existing block
    code_blocks[existing_key].text = code_blocks[existing_key].text .. "\n\n" .. block.text
    if path then
      code_blocks[existing_key].path = path
    end
  else
    -- Create new code block
    code_blocks[raw_name] = {
      name = raw_name,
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

  local block = code_blocks[name]
  if not block then
    return nil
  end

  -- Create a new visited set with current name added for this branch.
  -- This gives each recursion branch its own independent path, so the same
  -- fragment can be referenced from multiple sibling branches without being
  -- "consumed" (e.g. A references B and common_fragment, B also references
  -- common_fragment — both should resolve correctly).
  local new_visited = {}
  for k, v in pairs(visited) do new_visited[k] = v end
  new_visited[name] = true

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

      local ref_text = resolve_code(ref_name, new_visited)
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
  local lines = {}

  -- Build header based on configuration
  if config.enable_links then
    lines = {"| 代码段名称 | 文件路径 | 链接 |", "|-----------|----------|------|"}
  else
    lines = {"| 代码段名称 | 文件路径 |", "|-----------|----------|"}
  end

  local sorted_names = table_keys(blocks)
  table.sort(sorted_names)

  for _, name in ipairs(sorted_names) do
    local block = blocks[name]
    local path = block.path or "-"

    if config.enable_links then
      -- Generate link to the code block definition
      -- The code block should have lst-label as identifier
      local lst_label = "lst-" .. to_safe_id(name)
      local link = "[" .. name .. "](#" .. lst_label .. ")"
      table.insert(lines, "| " .. link .. " | " .. path .. " | 定义 |")
    else
      table.insert(lines, "| " .. name .. " | " .. path .. " |")
    end
  end

  return table.concat(lines, "\n")
end

local function generate_dependency_table()
  local lines = {}

  -- Build header based on configuration
  if config.enable_links then
    lines = {"| 代码段名称 | 依赖的模块 | 是否已定义 | 链接 |", "|-----------|-----------|-----------|------|"}
  else
    lines = {"| 代码段名称 | 依赖的模块 | 是否已定义 |", "|-----------|-----------|-----------|"}
  end

  local sorted_names = table_keys(dependencies)
  table.sort(sorted_names)

  local has_deps = false
  for _, name in ipairs(sorted_names) do
    local deps = dependencies[name]
    if #deps > 0 then
      has_deps = true
      for _, dep in ipairs(deps) do
        local defined = code_blocks[dep] and "✓" or "✗"

        if config.enable_links then
          -- Generate links to both the referencing block and the dependency
          local ref_lst_label = "lst-" .. to_safe_id(name)
          local dep_lst_label = "lst-" .. to_safe_id(dep)
          local ref_link = "[" .. name .. "](#" .. ref_lst_label .. ")"

          local dep_link
          if code_blocks[dep] then
            dep_link = "[" .. dep .. "](#" .. dep_lst_label .. ")"
          else
            dep_link = dep
          end

          table.insert(lines, "| " .. ref_link .. " | " .. dep_link .. " | " .. defined .. " | 引用 |")
        else
          table.insert(lines, "| " .. name .. " | " .. dep .. " | " .. defined .. " |")
        end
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
    block_positions = {}
  end

  -- Track block position before processing
  local caption = block.attributes and block.attributes.caption
  if caption and caption ~= "" then
    local attrs = parse_caption(caption)
    local name = attrs.name
    if not block_positions[name] then
      block_positions[name] = #block_positions + 1
    end
  end

  collect_process_block(block)
  return nil
end

function Meta(meta)
  if meta and meta.pantangle then
    -- Read base_dir
    if meta.pantangle.base_dir then
      local dir = pandoc.utils.stringify(meta.pantangle.base_dir)
      if dir and dir ~= "" then
        config.base_dir = dir
      end
    end

    -- Read show_dependencies option
    if meta.pantangle.show_dependencies ~= nil then
      config.show_dependencies = to_bool(meta.pantangle.show_dependencies)
    end

    -- Read show_fragments option
    if meta.pantangle.show_fragments ~= nil then
      config.show_fragments = to_bool(meta.pantangle.show_fragments)
    end

    -- Read enable_links option
    if meta.pantangle.enable_links ~= nil then
      config.enable_links = to_bool(meta.pantangle.enable_links)
    end
  end

  -- Don't reset here - reset at first CodeBlock call instead
  if not _pantangle_processed then
    _pantangle_processed = false  -- Reset for new document
    -- Reset block positions
    block_positions = {}
  end

  return meta
end

function Pandoc(doc)
  if _pantangle_processed then
    return doc
  end

  -- Check if we have any code blocks to process
  local has_code_blocks = next(code_blocks) ~= nil
  local has_lst_labels = false

  -- First pass: check for lst-labels without captions
  for _, block in ipairs(doc.blocks) do
    if block.t == "CodeBlock" and block.attr and is_lst_label(block.attr.identifier) then
      has_lst_labels = true
      break
    end
  end

  -- Only process if we have code blocks with captions or lst-labels
  if not has_code_blocks and not has_lst_labels then
    return doc
  end

  -- Process code blocks with captions (for export and dependencies)
  if has_code_blocks then
    build_dependencies()
    local resolved_blocks = resolve_all()
    export_code_blocks(resolved_blocks, config.base_dir)

    local summary_blocks = {}

    -- Only add summary if at least one section is enabled
    if config.show_fragments or config.show_dependencies then
      table.insert(summary_blocks, pandoc.Header(1, "代码总结", {id = "代码总结"}))
    end

    -- Add basic fragments summary if enabled
    if config.show_fragments then
      table.insert(summary_blocks, pandoc.Header(2, "基本情况", {id = "基本情况"}))

      local summary_table = generate_summary_table(resolved_blocks)
      for _, block in ipairs(pandoc.read(summary_table, "markdown").blocks) do
        table.insert(summary_blocks, block)
      end
    end

    -- Add dependency table if enabled
    if config.show_dependencies then
      local dep_table = generate_dependency_table()
      if dep_table then
        table.insert(summary_blocks, pandoc.Header(2, "依赖关系", {id = "依赖关系"}))
        for _, block in ipairs(pandoc.read(dep_table, "markdown").blocks) do
          table.insert(summary_blocks, block)
        end
      end
    end

    for _, block in ipairs(summary_blocks) do
      table.insert(doc.blocks, block)
    end
  end

  -- Second pass: modify all code blocks to add labels, remove file, add eval=false
  local modified_blocks = {}

  -- Reset caption occurrences counter for this pass
  caption_occurrences = {}

  for _, block in ipairs(doc.blocks) do
    if block.t == "CodeBlock" and block.attr then
      local has_caption = block.attr.attributes and block.attr.attributes.caption
      local has_lst_label = is_lst_label(block.attr.identifier)

      -- Process blocks with caption or lst- label
      if has_caption or has_lst_label then
        -- Get or generate caption
        local original_caption = has_caption and block.attr.attributes.caption or nil
        local lst_label = has_lst_label and block.attr.identifier or nil

        -- Parse caption to get display version (strip prefix like >, =, +)
        local parsed = original_caption and parse_caption(original_caption) or nil
        local display_caption = parsed and parsed.display_caption or original_caption

        -- Generate missing label or caption
        if original_caption and not lst_label then
          lst_label = caption_to_lst_label(original_caption)
        elseif lst_label and not original_caption then
          display_caption = lst_label_to_caption(lst_label)
          original_caption = display_caption
        end

        -- Track caption occurrences and add suffix for duplicates
        -- Get the base name from the original caption (for tracking)
        local base_caption = original_caption
        if base_caption then
          -- Initialize counter for this caption
          if not caption_occurrences[base_caption] then
            caption_occurrences[base_caption] = 0
          end
          caption_occurrences[base_caption] = caption_occurrences[base_caption] + 1

          -- Add suffix for subsequent occurrences (first gets no suffix)
          if caption_occurrences[base_caption] > 1 then
            local suffix = "-" .. (caption_occurrences[base_caption] - 1)
            lst_label = lst_label .. suffix
          end
        end

        -- Create new attributes, removing 'file' and 'caption' and adding 'eval=false'
        -- Note: caption is handled by FloatRefTarget, not by lstlisting environment
        -- This prevents duplicate caption in LaTeX output (codelisting + lstlisting)
        local new_attrs = {}
        for k, v in pairs(block.attr.attributes or {}) do
          if k ~= "file" and k ~= "caption" then
            new_attrs[k] = v
          end
        end

        -- DISABLED: caption should only be in FloatRefTarget, not in lstlisting options
        -- Always ensure caption is set (use display_caption without prefix)
        -- if display_caption then
        --   new_attrs["caption"] = display_caption
        -- end

        -- Add lst-cap for Quarto crossref compatibility (use display_caption)
        -- DISABLED: These attributes should not appear in LaTeX lstlisting output
        -- if display_caption then
        --   new_attrs["lst-cap"] = display_caption
        -- end

        -- Add eval=false to prevent re-processing
        -- DISABLED: This attribute should not appear in LaTeX lstlisting output
        -- new_attrs["eval"] = "false"

        -- Preserve original classes
        local classes = block.attr.classes or {}

        -- Create FloatRefTarget for Quarto crossref support
        if quarto and quarto.FloatRefTarget and lst_label then
          -- Parse caption as inline markdown (use display_caption)
          -- Use lst_label as fallback if display_caption is nil
          local caption_text = display_caption or lst_label
          local caption_inlines = {pandoc.Str(caption_text)}

          -- Create proper Caption structure for Quarto FloatRefTarget
          local caption_obj = nil
          if #caption_inlines > 0 then
            caption_obj = {
              long = pandoc.Plain(caption_inlines),
              short = caption_inlines
            }
          end

          -- Create the code block WITH the identifier (for markdown serialization)
          local code_block = pandoc.CodeBlock(
            block.text,
            pandoc.Attr(lst_label, classes, new_attrs)
          )

          -- Build content list with the code block (as Blocks, not wrapped in Plain)
          local content = {code_block}

          -- Build FloatRefTarget for Listing
          local float_ref_target = {
            identifier = lst_label,
            type = "Listing",
            content = content
          }

          -- Add caption_long and caption_short
          if caption_obj then
            float_ref_target.caption_long = caption_obj.long
            float_ref_target.caption_short = caption_obj.short
          end

          -- Return the FloatRefTarget
          block = quarto.FloatRefTarget(float_ref_target)
        else
          -- Fallback: use lst-label as identifier without FloatRefTarget
          block = pandoc.CodeBlock(
            block.text,
            pandoc.Attr(lst_label or "", classes, new_attrs)
          )
        end
      elseif block.attr.attributes and block.attr.attributes.caption then
        -- Has caption but no lst-label, just modify attributes
        -- Note: remove caption from attributes to prevent duplicate in LaTeX lstlisting
        local new_attrs = {}
        for k, v in pairs(block.attr.attributes) do
          if k ~= "file" and k ~= "caption" then
            new_attrs[k] = v
          end
        end
        -- DISABLED: These attributes should not appear in LaTeX lstlisting output
        -- new_attrs["eval"] = "false"
        -- Add lst-cap for crossref compatibility
        -- if block.attr.attributes.caption then
        --   new_attrs["lst-cap"] = block.attr.attributes.caption
        -- end
        local classes = block.attr.classes or {}
        block = pandoc.CodeBlock(
          block.text,
          pandoc.Attr(block.attr.identifier, classes, new_attrs)
        )
      end
    end
    table.insert(modified_blocks, block)
  end
  doc.blocks = modified_blocks

  _pantangle_processed = true

  return doc
end
