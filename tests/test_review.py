"""Behavioral checks for the read-only reviewer. Run from the repository root."""
import importlib.util
from io import BytesIO
from pathlib import Path
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "plugins/presentation-studio/skills/presentation-studio/scripts/review_pptx.py"
spec = importlib.util.spec_from_file_location("review", SCRIPT)
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


def fixture(pages):
    """Minimal in-memory parts. Slide numbers run opposite to presentation order."""
    output = BytesIO()
    with ZipFile(output, "w") as z:
        ids, rels = [], []
        for idx, (phrase, count, hidden) in enumerate(pages, 1):
            number = len(pages) + 1 - idx
            ids.append(f'<sldId r:id="r{number}"/>')
            target = "slides/" if idx % 2 else "/ppt/slides/"
            rels.append(f'<Relationship Id="r{number}" Type="r/slide" Target="{target}slide{number}.xml"/>')
            cards = "".join(
                f'<sp><spPr><xfrm><off x="{50 + i*300}" y="250"/><ext cx="260" cy="300"/>'
                '</xfrm><prstGeom prst="roundRect"/></spPr></sp>' for i in range(count)
            )
            z.writestr(f"ppt/slides/slide{number}.xml",
                       f'<sld show="{int(not hidden)}"><cSld><spTree>{cards}'
                       f'<sp><p><r><t>{phrase}</t></r></p></sp></spTree></cSld></sld>')
        z.writestr("ppt/presentation.xml",
                   '<presentation xmlns:r="urn:r"><sldIdLst>' + "".join(ids) +
                   '</sldIdLst><sldSz cx="1000" cy="750"/></presentation>')
        z.writestr("ppt/_rels/presentation.xml.rels", "<Relationships>" + "".join(rels) + "</Relationships>")
    return output


class ReviewTests(unittest.TestCase):
    def test_presentation_order_and_hidden(self):
        src = fixture([("第一张", 3, False), ("充分证明", 1, True),
                       ("第三张", 3, False), ("第四张", 1, False)])
        before = src.getvalue()
        out = review.inspect(src)
        self.assertEqual(out["hidden"], [2])
        self.assertEqual([s["pages"] for s in out["signals"]], [[1], [3], [1, 3]])
        self.assertEqual(before, src.getvalue())

    def test_isolated_contrast_and_term(self):
        src = fixture([("不是达到，而是超过 180 秒", 2, False), ("赋能", 1, False)])
        self.assertEqual(review.inspect(src)["signals"], [])

    def test_repetition_without_source_excerpt(self):
        src = fixture([("不是甲而是乙", 1, False), ("不是丙而是丁", 1, False),
                       ("全面提升，协同增效", 1, False)])
        out = review.inspect(src)
        self.assertEqual([s["pages"] for s in out["signals"]], [[1, 2], [3]])
        self.assertNotIn("不是丙", str(out))

    def test_real_example(self):
        src = ROOT / "examples/study-space/output/study-space-demo.pptx"
        before = src.read_bytes()
        out = review.inspect(src)
        self.assertEqual(out["pages"], 7)
        self.assertEqual(out["hidden"], [])
        self.assertEqual(before, src.read_bytes())


if __name__ == "__main__":
    unittest.main()
