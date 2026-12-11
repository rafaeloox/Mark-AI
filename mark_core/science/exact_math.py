"""Bounded exact arithmetic teaching tools, not a trained model."""
import hashlib
import math


def modexp(base, exponent, modulus):
    if exponent < 0 or modulus < 2:
        raise ValueError("Use a nonnegative exponent and a modulus of at least 2.")
    if max(n.bit_length() for n in (base, exponent, modulus)) > 4096:
        raise ValueError("Operands must fit in 4096 bits.")
    return str(pow(base, exponent, modulus))


def double_point(p, a, b, x, y):
    if not 3 < p <= 65535 or any(p % d == 0 for d in range(2, math.isqrt(p) + 1)):
        raise ValueError("Use a prime field between 5 and 65535 for this teaching tool.")
    if (4 * pow(a, 3, p) + 27 * pow(b, 2, p)) % p == 0:
        raise ValueError("The curve is singular.")
    if (y*y - x**3 - a*x - b) % p:
        raise ValueError("The point is outside the curve.")
    if y % p == 0:
        return "Vertical tangent. 2P is the point at infinity."
    slope = (3*x*x + a) * pow(2*y, -1, p) % p
    u = (slope*slope - 2*x) % p
    v = (slope*(x-u) - y) % p
    return f"Slope = {slope}. 2P = ({u}, {v})."


def hkdf_blocks(algorithm, length):
    size = hashlib.new(algorithm).digest_size
    if not 0 <= length <= 255 * size:
        raise ValueError("Length exceeds the HKDF range for this hash.")
    if length == 0:
        return "0 blocks. No output bytes."
    blocks = (length + size - 1) // size
    unit = "block" if blocks == 1 else "blocks"
    return f"{blocks} {unit}, including {length - (blocks - 1)*size} bytes from the final block."


