-- Extend the page/work picker with the headings in this chapter's Pandoc document.
local csl = require("csl")
local bibtex = require("bibtex")

local M = {}

function M.prepare(doc, state)
  local page = state.records.page
  if state.cfg.scope ~= "both" or page.type ~= "chapter" or not page.URL then return end

  local home = page.id == "index"
  state.targets = { { id = "work", label = "Whole book" } }
  if home then
    state.cfg["default-scope"] = "work"
  else
    table.insert(state.targets, { id = "page", label = "This chapter" })
  end

  doc:walk({ Header = function(header)
    if header.identifier == "" or (header.level == 1 and not home) then return end
    local label = pandoc.utils.stringify(header.content)
    local record = {}
    for key, value in pairs(page) do record[key] = value end
    -- Keep the original fragment in the URL even when it needs encoding in a BibTeX key.
    local fragment = header.identifier
    local key = fragment:match("^[%w-]+$") or pandoc.utils.sha1(fragment)
    record.id = page.id .. "-" .. key
    local scope = "section-" .. record.id
    record.title = home and label or page.title .. " — " .. label
    record.URL = page.URL .. "#" .. fragment
    for _, style in ipairs(state.styles) do
      state.variants[style.name][scope] = csl.render_one(record, style.path, state.lang)
    end
    state.bibtex[scope] = {
      text = bibtex.render(record, state.cfg, state.lang),
      filename = bibtex.filename(record, state.cfg),
    }
    table.insert(state.targets, { id = scope, label = label, fragment = fragment })
  end })
end

return M
