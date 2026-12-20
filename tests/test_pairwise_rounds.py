from pairwise_rounds import complete_rounds, parse_results


def test_parse_with_and_without_rep():
    assert parse_results(["y A B 1.0 7", "", "y A B 0.0", "y A B 0.5"]) == [
        ("y", "A", "B", 1.0, 7),
        ("y", "A", "B", 0.0, 2),
        ("y", "A", "B", 0.5, 3),
    ]


def test_incomplete_rounds_dropped():
    full_round = ["y A A 0.5", "y A B 1.0", "y B A 0.0", "y B B 0.5"]
    lines = (
        [f"{l} 1" for l in full_round]
        + [f"{l} 2" for l in full_round[:3]]
        + [f"{l} 3" for l in full_round]
    )
    kept, rounds, size = complete_rounds(parse_results(lines))
    assert rounds == [1, 3]
    assert size == 4
    assert [r[4] for r in kept] == [1] * 4 + [3] * 4


def test_partial_first_round_not_complete():
    kept, rounds, size = complete_rounds(parse_results(["y A B 1.0 1", "y B A 0.0 1"]))
    assert (kept, rounds, size) == ([], [], 4)
