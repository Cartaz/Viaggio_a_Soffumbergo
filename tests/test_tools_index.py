"""tools/README.md must list every tool exactly once, so the index cannot rot."""
from pathlib import Path
import re
import unittest

ROOT=Path(__file__).resolve().parents[1]
TOOLS=ROOT/"tools"


class ToolsIndexTests(unittest.TestCase):
    def test_every_tool_is_indexed_exactly_once(self):
        index=(TOOLS/"README.md").read_text(encoding="utf-8")
        listed=re.findall(r"^- `([^`]+)`",index,re.M)
        on_disk=sorted(p.name for p in TOOLS.iterdir()
                       if p.is_file() and p.suffix in {".py",".ps1",".cmd",".cpp"})
        duplicates=sorted({name for name in listed if listed.count(name)>1})
        self.assertEqual(duplicates,[],"listed more than once")
        self.assertEqual(sorted(set(on_disk)-set(listed)),[],"missing from tools/README.md")
        self.assertEqual(sorted(set(listed)-set(on_disk)),[],"indexed but not on disk")

    def test_unreal_editor_scripts_are_marked(self):
        index=(TOOLS/"README.md").read_text(encoding="utf-8")
        for path in TOOLS.glob("*.py"):
            if re.search(r"^\s*import unreal\b",path.read_text(encoding="utf-8"),re.M):
                self.assertRegex(index,rf"`{re.escape(path.name)}` \(UE\)",path.name)


if __name__=="__main__":
    unittest.main()
