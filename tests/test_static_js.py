"""Статические проверки фронтенда.

Регрессия quiz: classList.add(cond ? "picked" : "") бросал
SyntaxError на неверном ответе — викторина «зависала».
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
JS = sorted(ROOT.glob("apps/*/static/app.js"))


@pytest.mark.parametrize("path", JS, ids=lambda p: p.parent.parent.name)
def test_no_empty_class_token(path):
    src = path.read_text(encoding="utf-8")
    bad = re.findall(r"classList\.(?:add|remove)\([^()]*:\s*\"\"\s*\)", src)
    assert not bad, bad


@pytest.mark.parametrize("path", JS, ids=lambda p: p.parent.parent.name)
def test_js_syntax(path):
    node = shutil.which("node")
    if not node:
        pytest.skip("node не установлен")
    r = subprocess.run([node, "--check", str(path)], capture_output=True,
                       text=True)
    assert r.returncode == 0, r.stderr


def test_quiz_answer_check_failure_is_recoverable():
    src = (ROOT / "apps/quiz/static/app.js").read_text(encoding="utf-8")
    assert "Не удалось проверить ответ" in src
    assert 'btn.classList.add("wrong")' in src


def test_quiz_user_text_is_escaped():
    src = (ROOT / "apps/quiz/static/app.js").read_text(encoding="utf-8")
    for raw in ("\x24{q.question}", "\x24{t.title}", "\x24{opt}",
                "\x24{r.answer}"):
        assert raw not in src, raw


def test_quiz_editor_rows_skip_edit_form():
    src = (ROOT / "apps/quiz/static/app.js").read_text(encoding="utf-8")
    assert '.edit-item:not(.edit-form)' in src
