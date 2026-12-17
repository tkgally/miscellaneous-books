# About

This site publishes books from the past in forms that are easy to read and to use: web pages, EPUB, ODT, and JSON. It is run by Tom Gally, and it began in December 2026. The books have no common theme: they are books that he wanted to read, and the editions here were made first of all for his own reading. Anyone is welcome to read and use them.

## Which books

Every book here was chosen by Tom Gally. A book is included if:

- it is in the public domain in the United States, which in practice means that it was published before 1931 (a later book only where its public-domain status has been confirmed; its page says why);
- a good scan of it, with all of its text, is at the [Internet Archive](https://archive.org/). A picture missing from every scan does not keep a book out; the book’s notes on the text say what is missing, and a page of text missing from one copy may be supplied from another copy of the same edition.

When the Internet Archive has several scans of a book, the most complete and legible one is used. Where editions differ in their text, Tom Gally chooses which is transcribed. A book that already has a free digital edition elsewhere, such as at Project Gutenberg, may still be included: every text here is made afresh from the scan.

Each volume of a work in several volumes is a book of its own on this site, with its own page, EPUB, and ODT. The page of each volume links to the other volumes.

These books were written long ago. Some contain opinions about peoples, religions, women, and other matters that many readers now will find wrong or offensive. The texts are given as they were printed.

## How the texts are made

The texts are transcribed and checked by AI models made by AI companies, working from the page images of the scan. The models used for each book are recorded in its working notes in the repository. The method:

- Each page is transcribed by one model and then proofread against the page image by a different model.
- Where the two readings differ, a third reading, which is not told which is which, decides between them, and doubtful places are checked against enlarged images of the print.
- Pages of special kinds, such as the title page, tables, verse, footnotes, and publishers’ advertisements, are read again against the scan, and lists made by automatic checks (possible misprints, words that an OCR program reads differently, accents spelled more than one way) are settled on the scan.
- A model’s automatic output filter sometimes stops it from transcribing a page, although the page is ordinary text. Such a page is first read by an OCR program (Tesseract) and then corrected and proofread by a model against the page image; the book’s notes on the text name these pages.
- Before a book is published, a set of automatic checks must pass, and a sample of its pages is transcribed again from the scans and compared with the text word by word; every error found is corrected.
- After every ten books, pages chosen at random from all the published books are checked in the same way, and the number of errors found is shown on the page [How accurate the texts are](quality.html).

No transcription is free of errors. If you find one, please [report it on GitHub](https://github.com/tkgally/miscellaneous-books/issues), giving the book and the page or a few words of the passage. Corrected versions are published as needed; each book’s page lists its versions.

## The text

- The author’s words, spelling, capital letters, and punctuation are kept as printed, including old and inconsistent spellings.
- Spaces around punctuation follow modern practice. So do quotation marks that run over several lines or paragraphs: where older books repeat the opening mark at the start of every line of a quotation, only the opening and closing marks are kept, and a quotation of several paragraphs has an opening mark at each paragraph and a closing mark at the end.
- Words divided at the ends of lines are joined.
- Clear printer’s errors are corrected. Each correction is listed on the book’s page and recorded in the JSON with the printed reading.
- Headings printed in capitals are given in upper and lower case.
- Long passages printed in italic, such as whole paragraphs, are given in ordinary type on the web pages and in the EPUB and ODT. The JSON records the italics as printed.
- Illustrations and their captions are included. Footnotes are linked.
- The web pages, EPUB, and ODT begin with the book’s title page. They leave out some parts of the printed book, usually what stands before the title page, the printed table of contents, the index, and the publisher’s advertisements. The JSON has everything that was transcribed.
- A long text that the book does not divide into chapters, such as a diary or a run of letters, is divided into sections for reading, each with a title that says what it covers. These titles are not part of the book, and the JSON keeps the text undivided.

On the web pages you can show the page numbers of the printed book. Each number links to that page of the scan.

## Formats

- **Web pages**: one page for the title page and one for each chapter or other division.
- **EPUB**: for e-readers and reading apps.
- **ODT**: OpenDocument Text, for LibreOffice, Word, and other word processors. All books use the same named styles.
- **JSON**: the complete transcription with its structure, page breaks, and corrections. The other formats are built from it. See [the JSON format](json-format.html).

## Copyright

The books are in the public domain in the United States. The transcriptions, the markup, the text of this site, and the software that builds it are dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). You may copy, change, and republish them without asking. The scans belong to the Internet Archive’s collections and the libraries that made them; this site links to them and does not copy them, except for the illustrations. Readers outside the United States should check the copyright law of their own country.

## How the site is built

The source of every book, the tools, and the working notes are in the [GitHub repository](https://github.com/tkgally/miscellaneous-books). The site uses no trackers, no cookies, and no fonts or scripts from other sites. The only outside content is the optional viewer of scanned pages on each book’s page, which comes from the Internet Archive when you open it, and the EPUB and ODT files, which are downloaded from the repository on GitHub.

## Display settings

Every page has a settings button at the top right (two sliders). It opens a panel of settings: the colours (light, sepia, dark, or as your device is set), the size of the text, the typeface (serif, sans serif, or the one set in your browser), and the space between lines. Under “More settings” are the width of the column, justified or ragged lines, indented or spaced paragraphs, the space between letters and between words, the underlining of links, the dotted marks under corrected misprints, the page numbers of the printed book, whether your place in each book is remembered, and whether a bar of buttons is shown at the top of a chapter. The last button puts everything back as it was. The settings apply to every page of the site, except those that concern only the text of a book (justified lines, paragraphs, corrections, page numbers). The title and links at the top of each page grow with the text up to the sixth of the nine sizes and no further.

On the pages with the text of a book, a narrow bar appears at the top of the window once you have scrolled down. Its first button (a compass) opens a short menu: the home page of the site, the book’s own page, and the book’s table of contents. The others lead to the previous chapter, to the next chapter, and to the display settings, which stay in the same place on the screen as at the top of the page. When your place is remembered, it is remembered in each chapter: going to another chapter and coming back returns you to where you were.

The settings and your place in each book are kept in your own browser and are sent nowhere. If your browser does not run scripts, the button does not appear and the pages are shown with the site’s own settings, in light or dark colours as your device is set.
