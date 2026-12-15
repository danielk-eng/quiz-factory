"""Если фильтр контента отклоняет полный текст, LLM повторяется по фрагментам."""

import asyncio
import json

from apps.quiz.engine import QuizEngine
from core.llm import LLMResponse


def _payload(n: int) -> str:
    return json.dumps([
        {"question": f"Вопрос номер {i} про фрагмент?",
         "answer": f"ответ {i}",
         "distractors": ["а", "б", "в"],
         "explanation": "Факт из текста.",
         "type": "факт", "difficulty": 2}
        for i in range(n)
    ], ensure_ascii=False)


def test_chunks_recover_after_content_filter(tmp_path):
    eng = QuizEngine(tmp_path)
    text = "\n".join(f"Абзац {i}. " + "Спокойный энциклопедический факт. " * 30
                     for i in range(8))
    assert len(eng._split_chunks(text)) >= 2
    calls = []

    async def fake_chat(msgs, **kw):
        body = msgs[-1]["content"]
        calls.append(len(body))
        if "Фрагмент статьи" not in body:
            return LLMResponse(content="", finish_reason="content_filter",
                               offline=False, model="fake")
        return LLMResponse(content=_payload(4), finish_reason="stop",
                           offline=False, model="fake")

    eng.llm.chat = fake_chat
    qs = asyncio.run(eng._gen_llm("Статья", text, 5, 2.0, {"факт": 1.0}))
    assert qs and len(qs) >= 3
    assert len(calls) >= 2
    assert eng.llm_fallback_reason("Статья") == ""


def test_sensitive_sentences_removed_but_facts_kept():
    text = "Завод основан в 1909 году. Погиб на войне в 1916 году. Выпускал автомобили."
    cleaned = QuizEngine._strip_sensitive(text)
    assert "1909" in cleaned and "автомобили" in cleaned
    assert "войне" not in cleaned


def test_missing_article_message_is_human(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from apps.quiz import engine as E
    from apps.quiz.app import create_app

    async def missing(topic):
        raise RuntimeError("Client error '404 Not Found' for url 'https://ru.wikipedia.org/x'")

    app = create_app(tmp_path / "data")
    client = TestClient(app)
    monkeypatch.setattr(E.wiki, "fetch_article", missing)
    r = client.post("/api/quizzes", json={"topic": "нетакойстатьи"})
    assert r.status_code == 404
    assert "не найдена" in r.json()["detail"]
    assert "http" not in r.json()["detail"]
