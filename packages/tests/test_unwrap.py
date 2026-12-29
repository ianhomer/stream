import unittest

from stream.unwrap import unwrap

FIRST = "A paragraph that was wrapped by hand at about eighty characters, so"
SECOND = "that GitHub shows a break in the middle of the sentence."
JOINED = f"{FIRST} {SECOND}"


class UnwrapTest(unittest.TestCase):
    def test_joins_a_wrapped_paragraph(self):
        text = f"{FIRST}\n{SECOND}\n\n{FIRST}\r\n{SECOND}\n"
        self.assertEqual(unwrap(text), f"{JOINED}\n\n{JOINED}\n")

    def test_joins_every_line_of_a_paragraph(self):
        text = f"{FIRST}\n{FIRST}\n{SECOND}"
        self.assertEqual(unwrap(text), f"{FIRST} {JOINED}")

    def test_joins_a_wrapped_list_item(self):
        for marker in ("-", "- [ ]", "1.", "  *"):
            with self.subTest(marker):
                text = f"{marker} {FIRST}\n  {SECOND}\n{marker} Next"
                wanted = f"{marker} {JOINED}\n{marker} Next"
                self.assertEqual(unwrap(text), wanted)

    def test_counts_a_link_as_one_word(self):
        link = "[the guide to reviews](../common/pr-description.md)"
        text = f"A line that stops short of the link\n{link} and ends."
        self.assertEqual(unwrap(text), text.replace("\n", " "))

    def test_joins_a_line_that_starts_with_a_number_sign(self):
        for start in ("#227.", "#227 and on", "####### seven"):
            with self.subTest(start):
                text = f"{FIRST}\n{start}"
                self.assertEqual(unwrap(text), f"{FIRST} {start}")

    def test_joins_a_nested_item_in_a_loose_list(self):
        text = f"- One\n\n    - {FIRST}\n      {SECOND}"
        self.assertEqual(unwrap(text), f"- One\n\n    - {JOINED}")

    def test_keeps_short_lines(self):
        text = "Fixes #1\nFixes #2\n\nNames:\nstream"
        self.assertEqual(unwrap(text), text)

    def test_keeps_the_newlines_that_markdown_needs(self):
        long = FIRST
        for text in (
            f"```bash\n{long}\n{SECOND}\n```",
            f"````\n```\n{long}\n{SECOND}\n````",
            f"- ~~~\n  {long}\n  {SECOND}\n  ~~~",
            f"Run:\n\n    {long}\n    {SECOND}",
            f"Run:\n\n    - {long}\n    {SECOND}",
            f"- One\n\nRun:\n\n    1. {long}\n    {SECOND}",
            f"- One\n## Run\n\n    - {long}\n    {SECOND}",
            f"<pre>\n\n{long}\n{SECOND}\n</pre>",
            f"<!-- {long}\n\n{long}\n{SECOND} -->",
            f"<details>\n{long}\n{SECOND}\n</details>",
            f"| {long} |\n| --- |\n| {SECOND} |",
            f"{long} | b\n--- | ---\n{long} | d",
            f"> [!NOTE]\n> {long}\n> {SECOND}",
            f"## {long}\n{SECOND}",
            f"{long}\n## Handover",
            f"{long}\n```\ncode\n```",
            f"{long}\n- item",
            f"{long}\n---",
            f"{long}  \n{SECOND}",
            f"{long}\\\n{SECOND}",
        ):
            with self.subTest(text):
                self.assertEqual(unwrap(text), text)

    def test_joins_again_after_a_block(self):
        for block in (
            "```\ncode\n```",
            "<!-- note -->",
            "<br>\n",
            "<PRE>\n\n</PRE>",
        ):
            with self.subTest(block):
                text = f"{block}\n{FIRST}\n{SECOND}"
                self.assertEqual(unwrap(text), f"{block}\n{JOINED}")


if __name__ == "__main__":
    unittest.main()
