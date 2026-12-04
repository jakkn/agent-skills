"""Short codes are derived from the row id, so they are never reused.

The id is scrambled with a salt (multiplication modulo a prime) so codes
don't reveal how many links exist, then base62-encoded.
"""
ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
PRIME = 2_147_483_647  # 2**31 - 1


def encode(link_id: int, salt: int) -> str:
    n = (link_id * salt) % PRIME
    out = []
    while True:
        n, r = divmod(n, 62)
        out.append(ALPHABET[r])
        if n == 0:
            break
    return "".join(reversed(out))


def is_valid(code: str) -> bool:
    return 0 < len(code) <= 8 and all(c in ALPHABET for c in code)
