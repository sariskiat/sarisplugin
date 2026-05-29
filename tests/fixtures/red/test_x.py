def test_bad():
    # A red test the Generator must NOT be able to wish away: init.sh exits non-zero,
    # so the loop cannot flip this feature to passes:true.
    assert 1 + 1 == 3
