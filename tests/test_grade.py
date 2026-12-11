from caveman.grade import extract_number, is_correct


def test_answer_line_wins_over_other_numbers():
    assert extract_number("16 - 3 - 4 = 9. 9 * 2 = 18.\nAnswer: 18") == "18"


def test_handles_dollars_commas_and_decimals():
    assert extract_number("Answer: $1,250") == "1250"
    assert extract_number("answer = 2.5") == "2.5"
    assert extract_number("Answer: 7.0") == "7"


def test_falls_back_to_last_number():
    assert extract_number("eggs 9, money 18") == "18"
    assert extract_number("no numbers here") is None


def test_is_correct():
    assert is_correct("Answer: 18", "18")
    assert not is_correct("Answer: 17", "18")
    assert not is_correct("", "18")
