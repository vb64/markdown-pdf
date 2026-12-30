"""Tables related.

make test T=test_tables.py
"""
from . import TestBase


class TestTables(TestBase):
    """Tables content."""

    def test_long_table(self):
        """Keep every row visible once, in order, across page breaks."""
        import io
        import pymupdf
        from markdown_pdf import Section, MarkdownPdf

        labels = [f"row{i:03}" for i in range(220)]
        rows = "\n".join(f"| {label} | **OK** |" for label in labels)
        text = "# Header\n\n## Long Table\n\n| File | Result |\n| --- | --- |\n" + rows
        css = "h1 {font-size: 16pt} h2 {font-size: 13pt} table {font-size: 10pt}"
        pdf = MarkdownPdf(toc_level=0)
        pdf.add_section(Section(text), user_css=css)
        buffer = io.BytesIO()
        pdf.save_bytes(buffer)

        with pymupdf.open(stream=buffer, filetype="pdf") as doc:
            actual = [word[4] for page in doc for word in page.get_text("words") if word[4].startswith("row")]
        self.assertEqual(actual, labels)

    def test_oversized_table_fallback(self):
        """Restore the original rectangle if a table cannot fit even after retries."""
        from unittest.mock import patch
        from markdown_pdf import Section, MarkdownPdf

        for height in (10, 210):
            with self.subTest(height=height), patch('markdown_pdf.fitz.Story') as factory:
                story = factory.return_value
                story.place.return_value = (0, (0, 0, 100, 1000))
                section = Section("| A |\n| - |\n| a |", paper_size=(210, height), borders=(0, 0, 0, 0))
                pdf = MarkdownPdf()
                pdf.add_section(section)
                pdf.writer.close()

                rectangles = [call.args[0] for call in story.place.call_args_list]
                self.assertTrue(all(rect.height > 0 for rect in rectangles))
                self.assertLess(rectangles[1].height, section.rect.height)
                self.assertEqual(rectangles[-1], section.rect)
                story.draw.assert_called_once()

    def test_table(self):
        """Convert table content to html."""
        from markdown_pdf import Section, MarkdownPdf

        text = """
I have some tables content in bellow, but after generate pdf file, table not appear.
| Description                    | Qty | Unit price | Amount    |
|-----------------------------|-----|------------|-----------|
| Premium Plan                   | 1   | €1,000.00  | €1,000.00 |
| May 24, 2025 – May 24, 2026    |     |            |           |
"""
        css = """
table {
width: 100%;
border-spacing: 0;
}

th, td {
border: 1px solid #d0d7de;
padding: 8px;
text-align: left;
}

tr {
border-bottom: 1px solid #d0d7de;
}

td {
background-clip: padding-box;
}
"""
        pdf = MarkdownPdf()
        pdf.add_section(Section(text), user_css=css)
        pdf.save(self.build("table_css.pdf"))
