from app.domain.prompt import SYSTEM_PROMPT, build_user_prompt


def test_system_prompt_mentions_no_hallucination_rule():
    assert "知識庫" in SYSTEM_PROMPT
    assert "編造" in SYSTEM_PROMPT or "杜撰" in SYSTEM_PROMPT


def test_build_user_prompt_includes_all_contexts():
    contexts = [
        {"index": 1, "text": "Apple", "source": "doc1"},
        {"index": 2, "text": "Banana", "source": "doc2"},
    ]
    prompt = build_user_prompt("水果有哪些？", contexts)
    assert "Apple" in prompt
    assert "Banana" in prompt
    assert "水果有哪些？" in prompt
    assert "[doc:1]" in prompt
    assert "[doc:2]" in prompt
