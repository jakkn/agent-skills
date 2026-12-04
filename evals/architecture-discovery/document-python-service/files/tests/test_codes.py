from linkly.core import codes


def test_codes_unique_for_distinct_ids():
    seen = {codes.encode(i, 7919) for i in range(1, 5000)}
    assert len(seen) == 4999


def test_codes_valid():
    assert all(codes.is_valid(codes.encode(i, 7919)) for i in range(1, 100))
