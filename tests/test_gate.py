"""第8回: 品質ゲートのテスト（APIキー不要）。

FunctionModel は、決めたとおりに応答する偽モデル。1回目は検索を呼び、2回目に回答を返す。
回答に出典があるかどうかで、ゲートの判定が変わることを確かめる。
"""

import json

from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart, ToolReturnPart
from pydantic_ai.models.function import FunctionModel

from app import agent as agent_module
from app import gate

HIT = {"page_id": "lec02-main-p052", "lecture": 2, "page": 52, "content": "元の重みは固定し、差分だけを学習する"}
CASE = {"id": "lec02-lora", "question": "LoRAは何を固定しますか？", "expect_lecture": 2}


def fake_model(answer: str) -> FunctionModel:
    def respond(messages, info):
        searched = any(isinstance(p, ToolReturnPart) for m in messages for p in m.parts)
        if not searched:
            return ModelResponse(parts=[ToolCallPart("search_materials", {"query": "LoRA"})])
        return ModelResponse(parts=[TextPart(answer)])

    return FunctionModel(respond)


def test_citation_rule():
    searched, pages = ["search_materials"], {(2, 52)}
    assert gate.check_answer("元の重みは固定します（第2回・PDF p.52）", searched, [], 2, pages)["citation"]
    assert gate.check_answer("第2回 PDF p.51, p.52 を参照", searched, [], 2, pages)["expected_lecture"]
    checks = gate.check_answer("元の重みは固定します。", searched, [], 2, pages)
    assert not checks["citation"] and not checks["expected_lecture"]
    assert not gate.check_answer("（第3回・PDF p.12）", searched, [], 2, pages)["expected_lecture"]


def test_cited_ranges_are_parsed():
    """第8回 宿題（実装）: 出典の (回, 最初のページ, 最後のページ) を取り出せること。"""
    # 演習の実際の回答に出た書き方
    assert gate.cited_ranges("（第2回・PDF p.51, p.52）") == [(2, 51, 51), (2, 52, 52)]
    assert gate.cited_ranges("（第1回・PDF p.34、p.54）。") == [(1, 34, 34), (1, 54, 54)]
    assert gate.cited_ranges("（第3回・PDF p.18, 20）") == [(3, 18, 18), (3, 20, 20)]
    # そのほかの書き方
    assert gate.cited_ranges("（第2回・PDF p.51-53）") == [(2, 51, 53)]
    assert gate.cited_ranges("（第2回・PDF p.51－p.52）") == [(2, 51, 52)]
    assert gate.cited_ranges("（第2回・PDF p.18, 20-22）") == [(2, 18, 18), (2, 20, 22)]
    assert gate.cited_ranges("第3回・PDF p.18 と p.20 で説明") == [(3, 18, 18), (3, 20, 20)]
    assert gate.cited_ranges("第3回・PDF p.18, 20 と p.21") == [(3, 18, 18), (3, 20, 20), (3, 21, 21)]
    assert gate.cited_ranges("第3回・PDF p.18, 20・p.21") == [(3, 18, 18), (3, 20, 20), (3, 21, 21)]
    assert gate.cited_ranges("（第1回・PDF p.34）と（第3回・PDF p.12）") == [(1, 34, 34), (3, 12, 12)]
    assert gate.cited_ranges("出典はありません。") == []


def test_cited_ranges_read_p_pages_but_not_numbers_in_text():
    # 「p.」の付いた番号は、すぐ後に文字が続いてもページとして読む
    assert gate.cited_ranges("第2回・PDF p.52、p.99を参照") == [(2, 52, 52), (2, 99, 99)]
    # 「p.」のない本文の数字は、ページとして読まない
    assert gate.cited_ranges("第2回・PDF p.52、3.5秒で処理します") == [(2, 52, 52)]
    assert gate.cited_ranges("第2回・PDF p.52、5 件を検索します") == [(2, 52, 52)]
    assert gate.cited_ranges("第2回・PDF p.52、3〜5秒で処理します") == [(2, 52, 52)]
    assert gate.cited_ranges("出典は第2回・PDF p.52とp95レイテンシの計測ログです。") == [(2, 52, 52)]
    assert gate.cited_ranges("（第1回・PDF p.34、5つの工程）") == [(1, 34, 34)]


def test_cited_pages_rule():
    searched, pages = ["search_materials"], {(2, 51), (2, 52), (2, 54)}

    def ok(answer: str) -> bool:
        return gate.check_answer(answer, searched, [], 2, pages)["cited_pages_retrieved"]

    assert ok("固定します（第2回・PDF p.52）")
    assert ok("固定します（第2回・PDF p.51, p.52）")
    assert ok("固定します（第2回・PDF p.51-52）")
    assert not ok("固定します（第2回・PDF p.99）")
    assert not ok("固定します（第2回・PDF p.52, p.99）"), "1 ページでも検索していないページがあれば落とす"
    assert not ok("第2回・PDF p.52、p.99を参照"), "後ろに続くページも確かめる"
    assert not ok("第2回・PDF p.51, 52 と p.99"), "区切りが混ざっても、後ろに続くページを確かめる"
    assert not ok("固定します（第2回・PDF p.52-54）"), "範囲は、両端を取得していても間のページを確かめる"
    assert not ok("固定します（第1回・PDF p.52）"), "ページ番号が同じでも、回が違えば別のページ"
    assert not ok("固定します（第2回・PDF p.51-1000000000）"), "大きな範囲も、広げきらずにすぐ落とす"
    # 出典が無い回答は「出典」のルールで落ちるので、このルールでは落とさない
    assert ok("固定します。")
    assert "cited_pages_retrieved" in gate.CHECK_NAMES


def test_case_fails_when_citing_page_not_retrieved(monkeypatch):
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [HIT])
    r = gate.run_case(agent_module.agent, CASE, fake_model("元の重みは固定します（第2回・PDF p.99）"))
    assert r["checks"]["citation"] and r["checks"]["expected_lecture"]
    assert not r["checks"]["cited_pages_retrieved"] and not r["passed"]


def test_case_passes_with_citation(monkeypatch):
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [HIT])
    r = gate.run_case(agent_module.agent, CASE, fake_model("元の重みは固定します（第2回・PDF p.52）"))
    assert r["passed"]
    assert r["searches"] == 1 and r["requests"] == 2
    assert r["retrieved"] == [(2, 52)]


def test_case_result_can_be_saved_as_json(monkeypatch):
    """結果は MLflow とベースラインのファイルに JSON で保存する。保存できない型が混ざらないこと。"""
    from decimal import Decimal

    from pydantic_ai.usage import RunUsage

    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [HIT])
    monkeypatch.setattr(RunUsage, "cost", property(lambda self: Decimal("0.000123")), raising=False)
    r = gate.run_case(agent_module.agent, CASE, fake_model("元の重みは固定します（第2回・PDF p.52）"))
    assert r["cost_usd"] == 0.000123
    metrics = gate.summarize([[r], [r]])
    assert metrics["latency_sec_median"] <= metrics["latency_sec_max"]
    json.dumps({"rounds": [[r]], "metrics": metrics})


def test_case_fails_without_citation(monkeypatch):
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [HIT])
    r = gate.run_case(agent_module.agent, CASE, fake_model("元の重みは固定します。"))
    assert not r["passed"]
    assert not r["checks"]["citation"] and r["checks"]["searched"]


def test_search_error_is_detected(monkeypatch):
    def broken(*args, **kwargs):
        raise FileNotFoundError("検索DBがありません。")

    monkeypatch.setattr("app.retrieval.search", broken)
    r = gate.run_case(agent_module.agent, CASE, fake_model("（第2回・PDF p.52）"))
    assert not r["checks"]["no_search_error"] and not r["passed"]


def test_fingerprint_detects_instruction_change(monkeypatch):
    config = gate.load_gate_config()
    before = gate.fingerprint(agent_module, config)
    monkeypatch.setattr(agent_module, "INSTRUCTIONS", agent_module.INSTRUCTIONS + "- 口調はていねいにする。\n")
    after = gate.fingerprint(agent_module, config)
    assert gate.changed_categories(after, before) == ["指示"]


def test_regression_cases_are_well_formed():
    """ゲートを守るテスト。退行ケースの形が崩れたら、段階0で止まる。"""
    config = gate.load_gate_config()
    assert config["eval_set_version"].startswith("v")
    cases = gate.load_cases(config)
    assert cases
    ids = [c["id"] for c in cases]
    assert len(ids) == len(set(ids)), "id が重複しています"
    for c in cases:
        assert c["question"].strip()
        assert isinstance(c["expect_lecture"], int) and 1 <= c["expect_lecture"] <= 13
    json.dumps(cases, ensure_ascii=False)
