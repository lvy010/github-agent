from github_agent.parsing import detect_intents, parse_target


def test_parse_target_user():
    target = parse_target("请分析 @torvalds 的风格")
    assert target is not None
    assert target.kind == "user"
    assert target.owner == "torvalds"


def test_parse_target_repo():
    target = parse_target("评估 torvalds/linux 的维护节奏")
    assert target is not None
    assert target.kind == "repo"
    assert target.owner == "torvalds"
    assert target.repo == "linux"


def test_detect_intents():
    intent = detect_intents("看看 issues 和 PR 的处理节奏")
    assert intent.wants_issues is True
    assert intent.wants_prs is True

