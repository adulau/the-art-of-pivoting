-- Quarto 1.9 validates identifier.schema, but Pandoc's EPUB writer reads
-- identifier.scheme to emit the ONIX identifier-type refinement.
function Meta(meta)
  if meta.citation and meta.citation.isbn then
    local isbn = pandoc.utils.stringify(meta.citation.isbn):gsub("-", "")
    meta.identifier = { text = "urn:isbn:" .. isbn, scheme = "ISBN-13" }
  end
  return meta
end
