// Cover and chapter styling inspired by the MISP User Guide.
#let book-title = [$title$]
#let book-subtitle = [$subtitle$]
#let book-author = "$for(by-author)$$it.name.literal$$sep$, $endfor$"
#let ink = rgb("#183447")
#let accent = rgb("#007b96")

#show: doc => {
  set document(title: book-title, author: book-author)
  {
    set page(paper: "a4", margin: 0pt, numbering: none)
    place(top, rect(width: 100%, height: 173mm, fill: ink, stroke: none))
    place(top + left, dx: 24mm, dy: 20mm)[
      #image("img/verdier.jpg", width: 122mm, height: 82mm, fit: "contain",
        alt: "Poétique de la ligne by Fabienne Verdier")
      #v(15mm)
      #text(size: 40pt, weight: "bold", fill: white, book-title)
      #v(5mm)
      #rect(width: 30mm, height: 3pt, fill: rgb("#24bed3"), stroke: none)
    ]
    place(top + left, dx: 24mm, dy: 192mm, block(width: 162mm)[
      #text(size: 18pt, weight: "semibold", fill: ink, book-subtitle)
      #v(8mm)
      #text(size: 12pt, fill: accent, book-author)
      #v(3mm)
      #text(size: 10pt)[$date$]
    ])
    box(height: 100%, width: 0pt)
    pagebreak()
  }

  counter(page).update(1)
  set text(lang: "$lang$", fill: ink)
  show link: set text(fill: accent)
  outline(title: [Contents], depth: $toc-depth$)

  show heading.where(level: 1): heading => {
    pagebreak(weak: true)
    set text(size: 26pt, weight: "bold")
    heading
  }
  doc
}
