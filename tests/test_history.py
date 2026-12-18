from voice_assistant.llm import trim_history


def _conv(n):
    msgs = [{"role": "system", "content": "sys"}]
    for i in range(n):
        msgs.append({"role": "user" if i % 2 == 0 else "assistant", "content": str(i)})
    return msgs


def test_short_history_unchanged():
    msgs = _conv(4)
    assert trim_history(msgs, 12) == msgs


def test_long_history_keeps_system_and_latest():
    out = trim_history(_conv(30), 6)
    assert out[0]["role"] == "system"
    assert len(out) == 7
    assert out[-1]["content"] == "29"


def test_no_system_prompt():
    msgs = [{"role": "user", "content": str(i)} for i in range(10)]
    assert len(trim_history(msgs, 4)) == 4
