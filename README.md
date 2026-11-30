# The Art of Pivoting

Techniques for Intelligence Analysts to Discover New Relationships in a Complex World

- [PDF](https://raw.githubusercontent.com/adulau/the-art-of-pivoting/refs/heads/main/output/the-art-of-pivoting.pdf)
- [HTML](https://www.foo.be/the-art-of-pivoting/)
- [EPUB](https://raw.githubusercontent.com/adulau/the-art-of-pivoting/refs/heads/main/output/the-art-of-pivoting.epub)
- [Quarto source](book/index.qmd)

![Poétique de la ligne, exposition de Fabienne Verdier au Domaine de Chaumont-sur-Loire, 2025](https://raw.githubusercontent.com/adulau/the-art-of-pivoting/refs/heads/main/book/img/verdier.jpg)

## Abstract

This book explores how intelligence and cyber-security analysts can uncover hidden links between threat actor infrastructure and ongoing investigations by pivoting on both classic and unconventional indicators — many of which are often overlooked. The material is grounded in empirical, field-tested strategies used in cyber-security, digital forensics, cyber threat intelligence, and intelligence analysis more broadly.

Our goal is to provide analysts with a practical toolkit of analytical methods, supported by real-world examples, to enhance investigative workflows without locking them into a single mindset, strict model, or overly rigid technical strategy. Instead, the book encourages creative exploration, data-driven reasoning, and the use of diverse data points — from traditional IOCs to subtle metadata traces — as part of a flexible and repeatable analytical process.

The approach presented throughout this book is intentionally built upon open-source tooling, most notably the MISP threat intelligence platform and the AIL Project. By relying on transparent and widely adopted tools, every technique described here can be reproduced, validated, and reused by analysts, researchers, educators, or incident response teams. This ensures that the methodology is not theoretical or proprietary, but openly verifiable, community-driven, and designed to evolve. The book itself follows the same philosophy: it is an open, living document, publicly versioned, and contributions are [welcomed directly via Git](https://github.com/adulau/the-art-of-pivoting). Readers are encouraged to experiment, improve, and extend the content, making the entire workflow repeatable, auditable, and collaborative within the wider defensive security community.

## Source

- [PDF - The Art of Pivoting - Techniques for Intelligence Analysts to Discover New Relationships in a Complex World](https://raw.githubusercontent.com/adulau/the-art-of-pivoting/refs/heads/main/output/the-art-of-pivoting.pdf)
- [Markdown - The Art of Pivoting - Techniques for Intelligence Analysts to Discover New Relationships in a Complex World](https://github.com/adulau/the-art-of-pivoting/tree/main/book)
- [EPUB - The Art of Pivoting - Techniques for Intelligence Analysts to Discover New Relationships in a Complex World](https://raw.githubusercontent.com/adulau/the-art-of-pivoting/refs/heads/main/output/the-art-of-pivoting.epub)

## Build the book

Install [Quarto 1.9.38 or later](https://quarto.org/docs/download/). The book uses Quarto’s bundled Typst compiler for PDF output.

```sh
quarto render book
quarto preview book --to html
```

The render writes the website, `the-art-of-pivoting.pdf` and `the-art-of-pivoting.epub` to `book/_book/`. Use `quarto render book --to html`, `--to typst` or `--to epub` to build one format. Edit the chapter files listed in [book/_quarto.yml](book/_quarto.yml).

Set the book’s ISBN-13 in the Quarto project’s `citation.isbn` field. The web citation metadata, PDF cover and license page read that field. The bundled ISBN extension also uses it for the EPUB publication identifier.

The web edition’s **Cite this** control exports formatted references and BibTeX for the book, a chapter, or an individual heading. The project bundles [cite-this 1.0.0](https://github.com/lsbjordao/quarto-cite-this/tree/1.0.0) under its MIT license and retains the bundled CSL styles’ license. The local adaptation uses the active profile’s site URL, the existing heading IDs and the edition metadata in `book/_quarto.yml`. The license page includes a whole-book reference in the PDF and EPUB.

The [pivoting glossary](book/img/pivoting-glossary.mmd) and [analytical strategy diagrams](book/img/strategies/) have editable Mermaid sources and use a shared theme. All three editions use the generated SVGs. Use the existing Mermaid classes `observed`, `forecast`, and `unresolved` for evidence status. After editing a source or the theme, regenerate the figures with Mermaid CLI 11.12.0.

```sh
cd book/img
for diagram in pivoting-glossary.mmd strategies/*.mmd; do
  mmdc -c strategies/mermaid.json -C strategies/theme.css -i "$diagram" -o "${diagram%.mmd}.svg"
done
mmdc -c strategies/mermaid.json -C strategies/theme.css -i pivoting-glossary.mmd -o pivoting-glossary.png -s 2
```

Set `book.date` in `book/_quarto.yml` to the publication day of each new edition (YYYY-MM-DD). The website, PDF cover and EPUB metadata use that date. Keep it fixed when rebuilding the same edition. If you reissue the standalone HTML in `output/`, update its title-page date and `dcterms.date` together.

To prepare a release, run `./tools/build.sh` from the repository root. It renders the book and refreshes the PDF and EPUB under `output/`. Commit those two files to update the public download links when the release reaches `main`. Use the complete `book/_book/` directory for the website.

The web and PDF typesetting adapt the [MISP User Guide](https://github.com/MISP/misp-book/tree/df3ec9a6a7628ed7adb77b84a57a011620e517e7) styles under CC BY-SA 4.0. The web edition uses the same system font stacks. The PDF embeds Source Sans 3 for prose and Source Code Pro for code. Both fonts are bundled under the SIL Open Font License with their license texts and source checksums in [book/assets/fonts](book/assets/fonts/). The cover and sidebar use the existing photograph of Fabienne Verdier’s work.

### GitHub Pages

Set **Settings → Pages → Source** to **GitHub Actions** before merging the publishing workflow. It builds the book on pull requests and publishes the website with its PDF and EPUB downloads after pushes to `main`. To publish again, run **Build and publish Quarto book** from the Actions tab on `main`. [GitHub Pages site](https://adulau.github.io/the-art-of-pivoting/).

## Hardcopy - printed version

- [Printed version](https://www.lulu.com/shop/alexandre-dulaunoy/the-art-of-pivoting-techniques-for-intelligence-analysts-to-discover-new-relationships-in-a-complex-world/paperback/product-q6wyrgq.html?page=1&pageSize=4) - I was curious, so I decided to self-publish on Lulu after a few people asked for a physical copy. I have no idea about the print quality or the final result, this is just a test. Any revenue from the book (if there is any) will be redistributed to support open-source projects.

## License

The Art of Pivoting: Techniques for Intelligence Analysts to Discover New Relationships is licensed under a Creative Commons Attribution-ShareAlike 4.0 International License.

## DOI

-  10.13140/RG.2.2.35566.68160
