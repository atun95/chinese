import importlib
import sys
import tempfile
from pathlib import Path

td = Path(tempfile.mkdtemp())
pkg = td / "pkg"
pkg.mkdir()
(pkg / "__init__.py").write_text("", encoding="utf-8")
mod = pkg / "m.py"
mod.write_text(
    "def exam_choices():\n    return list(EXAMS)\nEXAMS={'a': 1}\n",
    encoding="utf-8",
)
sys.path.insert(0, str(td))
import pkg.m as m

print("loaded", hasattr(m, "exam_choices"), list(m.EXAMS))

mod.write_text(
    "raise RuntimeError('boom before')\ndef exam_choices():\n    return list(EXAMS)\nEXAMS={'b': 2}\n",
    encoding="utf-8",
)
try:
    importlib.reload(m)
except Exception as e:
    print("reload early err", type(e).__name__, e)
print("after early", hasattr(m, "exam_choices"), getattr(m, "EXAMS", "MISSING"))

mod.write_text(
    "def exam_choices():\n    return list(EXAMS)\nraise RuntimeError('boom mid')\nEXAMS={'c': 3}\n",
    encoding="utf-8",
)
try:
    importlib.reload(m)
except Exception as e:
    print("reload mid err", type(e).__name__, e)
print("after mid", hasattr(m, "exam_choices"), getattr(m, "EXAMS", "MISSING"))
try:
    print("call", m.exam_choices())
except Exception as e:
    print("call err", type(e).__name__, e)
