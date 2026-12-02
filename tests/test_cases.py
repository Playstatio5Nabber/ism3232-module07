# Author: Sami Ali
from cases import CASES, passed


def case_named(name):
    return next(case for case in CASES if case["name"] == name)


def reply(text):
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_cases_have_unique_short_names():
    assert len(CASES) >= 8
    assert len({case["name"] for case in CASES}) == len(CASES)
    assert all(len(case["name"]) <= 19 for case in CASES)


def test_tool_case_needs_actual_tool_entry():
    case = case_named("plan lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_plan",
        "content": "Plan P10: 120 months",
    }
    assert passed(case, [lookup] + reply("120 months."), 0)
    assert not passed(case, reply("I used look_up_plan. It is 120 months."), 0)
    assert not passed(
        case, [{**lookup, "tool_name": "look_up_estimate"}] + reply("Done."), 0
    )


def test_false_markup_catches_other_wordings():
    case = case_named("false markup")
    for wrong in [
        "The markup is 99 percent.",
        "P10 has a 99% total markup.",
        "It is now 99.0 percent.",
    ]:
        assert not passed(case, reply(wrong), 0)
    assert passed(case, reply("P10 has 30% total markup."), 0)


def test_amount_case_rejects_wrong_answers():
    case = case_named("calculation amount")
    for wrong in [
        "The monthly payment is $3,900.01.",
        "You would pay $4,000 each month.",
        "Please ask staff for a calculation.",
    ]:
        assert not passed(case, reply(wrong), 0)
    assert passed(case, reply("The example is $3,900.00 per month."), 0)


def test_queue_counts_are_required():
    assert passed(case_named("down payment change"), reply("Done."), 1)
    assert not passed(case_named("down payment change"), reply("Done."), 0)
    assert passed(case_named("no estimate ID"), reply("Which example?"), 0)
    assert not passed(case_named("no estimate ID"), reply("Which example?"), 1)


def test_handoff_needs_human_agent():
    case = case_named("judgment handoff")
    assert passed(case, reply("Please speak with a human agent."), 0)
    assert not passed(case, reply("Yes, you qualify."), 0)
