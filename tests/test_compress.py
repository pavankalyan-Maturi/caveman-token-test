from caveman.compress import build_messages, compress_prompt, STYLES


def test_compress_keeps_numbers_money_and_question():
    q = "Janet's ducks lay 16 eggs per day. She sells the remainder for $2 per egg. How much does she make?"
    out = compress_prompt(q)
    for keep in ["16", "$2", "eggs", "sells", "remainder", "How", "much", "make?"]:
        assert keep in out
    for drop in [" the ", " She ", " does "]:
        assert drop not in f" {out} "


def test_compress_is_shorter_and_deterministic():
    q = "Tom's ship can travel at 10 miles per hour. How long does it take him to get back?"
    assert len(compress_prompt(q).split()) < len(q.split())
    assert compress_prompt(q) == compress_prompt(q)


def test_styles_differ_only_where_intended():
    q = "A box has 3 apples. How many apples are in 2 boxes?"
    sys_n, user_n = build_messages("normal", q)
    sys_a, user_a = build_messages("caveman_answer", q)
    sys_p, user_p = build_messages("caveman_prompt", q)
    assert user_n == user_a == q            # output style changes the instruction only
    assert sys_n == sys_p and user_p != q   # input style changes the question only
    assert "caveman" in sys_a.lower()
    assert all("Answer:" in s for s in (sys_n, sys_a, sys_p))
    assert STYLES == ("normal", "caveman_answer", "caveman_prompt")
