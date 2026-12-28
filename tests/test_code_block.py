"""代码块应渲染为带框文本框（单格表格、四边单线边框），而非裸段落。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "scripts" / "src"))

from papermaker.builder import DocumentBuilder  # noqa: E402
from papermaker.model import Block, Plan  # noqa: E402
from papermaker.ns import CONTENT_WIDTH_TWIPS, w  # noqa: E402


def _builder() -> DocumentBuilder:
    plan = Plan(cover=[], toc_entries=[], abstract=[], body=[],
                references=[], appendix=[], meta={})
    return DocumentBuilder(plan, Path("."))


class CodeBlockBoxTest(unittest.TestCase):
    def test_code_block_is_single_bordered_cell(self) -> None:
        builder = _builder()
        builder.render_code(Block(
            kind="code", language="bash",
            text="env/R/bin/Rscript.exe scripts/01_load.R  # 完整性校验\n"
                 "env/R/bin/Rscript.exe scripts/02_clean.R  # 语言解析"))

        tables = builder.body.findall(w("tbl"))
        self.assertEqual(len(tables), 1)
        table = tables[0]

        borders = table.find(f"{w('tblPr')}/{w('tblBorders')}")
        for side in ("top", "left", "bottom", "right"):
            border = borders.find(w(side))
            self.assertEqual(border.get(w("val")), "single", side)
            self.assertEqual(border.get(w("sz")), "6", side)

        width = table.find(f"{w('tblPr')}/{w('tblW')}")
        self.assertEqual(width.get(w("w")), str(CONTENT_WIDTH_TWIPS))
        self.assertEqual(width.get(w("type")), "dxa")

        cells = table.findall(f"{w('tr')}/{w('tc')}")
        self.assertEqual(len(cells), 1)
        paragraphs = cells[0].findall(w("p"))
        self.assertEqual(len(paragraphs), 2)
        texts = ["".join(node.text or "" for node in para.iter(w("t")))
                 for para in paragraphs]
        self.assertIn("01_load.R", texts[0])
        self.assertIn("完整性校验", texts[0])
        self.assertIn("02_clean.R", texts[1])

        # 表格之后必须跟一个段落
        self.assertEqual(builder.body[-1].tag, w("p"))

    def test_empty_code_block_still_renders_box(self) -> None:
        builder = _builder()
        builder.render_code(Block(kind="code", text=""))
        cells = builder.body.findall(f"{w('tbl')}/{w('tr')}/{w('tc')}")
        self.assertEqual(len(cells), 1)
        self.assertEqual(len(cells[0].findall(w("p"))), 1)


if __name__ == "__main__":
    unittest.main()
