// Print typography adapted from MISP/misp-book, assets/pdf (CC BY-SA 4.0).
#let book-title = [$title$]
#let book-subtitle = [$subtitle$]
#let book-author = "$for(by-author)$$it.name.literal$$sep$, $endfor$"
#let ink = rgb("#183447")
#let accent = rgb("#007b96")
#let muted = rgb("#526879")
#let border = rgb("#d8e3e9")
#let surface = rgb("#f3f7f9")

// Keep Pandoc's highlighted tokens and allow a code block to span pages.
#let Skylighting(fill: none, number: false, start: 1, sourcelines) = {
  let lines = ()
  for (i, line) in sourcelines.enumerate() {
    if number { lines.push(text(fill: muted)[#(start + i) #h(6pt)]) }
    lines.push(line)
    lines.push(EndLine())
  }
  block(
    width: 100%, breakable: true, fill: rgb("#f3f6f8"),
    stroke: (left: 1.5pt + rgb("#c6d7df")), inset: 10pt, radius: 3pt,
  )[
    #set text(font: "$codefont$", size: 8.5pt)
    #set par(justify: false, leading: 0.4em, spacing: 0pt, first-line-indent: 0pt)
    #lines.join()
  ]
}

#show: doc => {
  set document(title: book-title, author: book-author)
  set text(font: "$mainfont$", size: $fontsize$, lang: "$lang$", fill: ink)
  set par(justify: false, leading: 0.58em, spacing: 0.75em)

  {
    set page(paper: "a4", margin: 0pt, numbering: none)
    place(top, rect(width: 100%, height: 180mm, fill: ink, stroke: none))
    place(top + left, dx: 24mm, dy: 20mm)[
      #image("img/verdier.jpg", width: 122mm, height: 82mm, fit: "contain",
        alt: "Poétique de la ligne by Fabienne Verdier")
      #v(15mm)
      #text(size: 42pt, weight: "bold", fill: white, book-title)
      #v(5mm)
      #rect(width: 30mm, height: 3pt, fill: rgb("#24bed3"), stroke: none)
    ]
    place(top + left, dx: 24mm, dy: 199mm, block(width: 162mm)[
      #text(size: 18pt, weight: "semibold", fill: ink, book-subtitle)
      #v(12pt)
      #text(size: 11pt, fill: muted, book-author)
      #v(8pt)
      #text(size: 10pt, fill: muted)[$date$]
$if(citation.isbn)$
      #v(4pt)
      #text(size: 10pt, fill: muted)[ISBN $citation.isbn$]
$endif$
    ])
    box(height: 100%, width: 0pt)
    pagebreak()
  }

  set page(
    paper: "a4", margin: (x: 23mm, y: 22mm), numbering: "1",
    header: context {
      let chapters = heading.where(level: 1)
      let previous = query(chapters.before(here()))
      let opens-chapter = query(chapters).any(h => h.location().page() == here().page())
      if previous.len() > 0 and not opens-chapter {
        set text(size: 8pt, fill: muted)
        block(width: 100%, inset: (bottom: 5pt), stroke: (bottom: 0.4pt + border))[
          #grid(columns: (auto, 1fr), column-gutter: 12pt, upper(book-title),
            align(right, previous.last().body))
        ]
      }
    },
    footer: context {
      set text(size: 8pt, fill: muted)
      block(width: 100%, inset: (top: 5pt), stroke: (top: 0.4pt + border))[
        #grid(columns: (1fr, auto), book-title,
          text(fill: accent, counter(page).display("1")))
      ]
    },
  )
  counter(page).update(1)
  show link: set text(fill: accent)
  show ref: set text(fill: accent)

  {
    show outline.entry: entry => {
      set text(size: 10pt)
      block(below: 12pt, link(entry.element.location())[
        #entry.element.body #h(1fr) #entry.page()
      ])
    }
    outline(title: [Contents], depth: $toc-depth$, indent: 0pt)
  }
  pagebreak(weak: true)

  set par(justify: true, spacing: 1.2em, first-line-indent: (amount: 1.25em, all: true))
  show heading: set par(justify: false, first-line-indent: 0pt)
  show heading.where(level: 1): chapter => {
    pagebreak(weak: true)
    block(width: 100%, above: 6mm, below: 16pt)[
      #text(size: 27pt, weight: "bold", chapter.body)
      #v(10pt)
      #rect(width: 18mm, height: 2pt, fill: accent, stroke: none)
    ]
  }
  show heading.where(level: 2): set text(size: 17pt, weight: "semibold")
  show heading.where(level: 2): set block(above: 20pt, below: 9pt)
  show heading.where(level: 3): set text(size: 12.5pt, weight: "semibold")
  show heading.where(level: 3): set block(above: 14pt, below: 6pt)
  show heading.where(level: 4): set text(size: 11pt, weight: "semibold", fill: muted)

  set list(indent: 12pt, body-indent: 6pt, spacing: 4pt)
  set enum(indent: 12pt, body-indent: 6pt, spacing: 4pt)
  set terms(spacing: 8pt)
  show list: set par(justify: false, first-line-indent: 0pt)
  show enum: set par(justify: false, first-line-indent: 0pt)
  show terms: set par(justify: false, first-line-indent: 0pt)
  show quote: set par(justify: false, first-line-indent: 0pt)

  show raw: set text(font: "$codefont$", size: 8.5pt)
  show raw.where(block: true): set block(fill: surface, inset: 10pt, radius: 3pt, breakable: true)
  show raw.where(block: true): set par(justify: false, first-line-indent: 0pt)

  set figure(gap: 7pt)
  show figure: set align(center)
  show figure.caption: set text(size: 8.5pt, fill: muted)
  show figure.caption: set par(justify: false, leading: 0.4em, first-line-indent: 0pt)
  set table(
    inset: (x: 7pt, y: 6pt),
    stroke: (bottom: 0.35pt + border),
    fill: (x, y) => if y == 0 { ink } else if calc.even(y) { surface } else { white },
  )
  show table: set text(size: 9pt)
  show table: set par(justify: false, leading: 0.4em, spacing: 4pt, first-line-indent: 0pt)
  show table.cell.where(y: 0): set text(fill: white, weight: "semibold")

  doc
}
