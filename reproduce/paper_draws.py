"""The window draws of the paper's own resampling code, repeated in plain Python.

The paper's intervals resampled the windows with numpy's default generator:
    numpy.random.default_rng(seed).integers(0, n, size=(resamples, n), dtype=numpy.int32)
This file makes the same draws without numpy: the PCG64 generator, seeded through
numpy's SeedSequence, and Lemire's method for a bounded integer. table5.py and
table7_table8.py use it by default; with --python-draws they use Python's own `random`.

The race of Table 5 drew its sign flips as
    numpy.random.default_rng(seed).integers(0, 2, size=(20000, n), dtype=numpy.int8)
in five blocks; `sign_bits` repeats those draws (one bit from each byte of a 32-bit draw).
"""
from itertools import cycle

M32 = 0xFFFFFFFF
M64 = 0xFFFFFFFFFFFFFFFF
M128 = (1 << 128) - 1


def _seed_words(seed, pool_size=4):
    """numpy SeedSequence(seed).generate_state(4, uint64), for an int seed with no spawn key."""
    entropy = []
    while True:
        entropy.append(seed & M32)
        seed >>= 32
        if seed == 0:
            break
    hash_const = 0x43B0D7E5

    def hashmix(value):
        nonlocal hash_const
        value = (value ^ hash_const) & M32
        hash_const = (hash_const * 0x931E8875) & M32
        value = (value * hash_const) & M32
        return value ^ (value >> 16)

    def mix(x, y):
        result = (0xCA01F9DD * x - 0x4973F715 * y) & M32
        return result ^ (result >> 16)

    pool = [hashmix(entropy[i]) if i < len(entropy) else hashmix(0) for i in range(pool_size)]
    for i_src in range(pool_size):
        for i_dst in range(pool_size):
            if i_src != i_dst:
                pool[i_dst] = mix(pool[i_dst], hashmix(pool[i_src]))
    for i_src in range(pool_size, len(entropy)):
        for i_dst in range(pool_size):
            pool[i_dst] = mix(pool[i_dst], hashmix(entropy[i_src]))
    words32 = []
    hash_b = 0x8B51F9DD
    source = cycle(pool)
    for _ in range(8):
        value = (next(source) ^ hash_b) & M32
        hash_b = (hash_b * 0x58F38DED) & M32
        value = (value * hash_b) & M32
        words32.append(value ^ (value >> 16))
    return [words32[2 * i] | (words32[2 * i + 1] << 32) for i in range(4)]


class PaperDraws:
    """numpy's PCG64 bit generator with its 32-bit buffer, and integers(0, n) by Lemire's method."""
    MULT = (0x2360ED051FC65DA4 << 64) | 0x4385DF649FCCF645

    def __init__(self, seed):
        s0, s1, i0, i1 = _seed_words(seed)
        self.inc = ((((i0 << 64) | i1) << 1) | 1) & M128
        self.state = 0
        self._step()
        self.state = (self.state + ((s0 << 64) | s1)) & M128
        self._step()
        self.spare = None

    def _step(self):
        self.state = (self.state * self.MULT + self.inc) & M128

    def _next64(self):
        self._step()
        rot = self.state >> 122
        value = ((self.state >> 64) ^ self.state) & M64
        return ((value >> rot) | (value << ((-rot) & 63))) & M64

    def _next32(self):
        if self.spare is not None:
            value, self.spare = self.spare, None
            return value
        value = self._next64()
        self.spare = value >> 32
        return value & M32

    def integer_below(self, n):
        """One integer in 0 .. n-1."""
        rng = n - 1
        m = self._next32() * n
        leftover = m & M32
        if leftover < n:
            threshold = (M32 - rng) % n
            while leftover < threshold:
                m = self._next32() * n
                leftover = m & M32
        return m >> 32

    def row(self, n):
        """One resample: n window positions drawn with replacement."""
        return [self.integer_below(n) for _ in range(n)]

    def sign_bits(self, n):
        """One block of n draws of integers(0, 2, dtype=int8), in one call as numpy makes them:
        bytes taken low to high from 32-bit draws, the top bit of each."""
        bits = []
        while len(bits) < n:
            word = self._next32()
            for shift in (7, 15, 23, 31):
                if len(bits) < n:
                    bits.append((word >> shift) & 1)
        return bits
