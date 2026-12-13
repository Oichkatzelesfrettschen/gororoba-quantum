"""Left multiplication by a real Cayley-Dickson vector using phased Walsh butterflies."""

import numpy as np


def require(test: object, label: str) -> None:
    if not test:
        raise ArithmeticError(label)


def butterfly(z: np.ndarray, width: int) -> None:
    block = z.reshape(-1, 2, width)
    temp = block[:, 0].copy()
    block[:, 0] += block[:, 1]
    block[:, 1] = temp - block[:, 1]


class Left:
    """Cache high-bit Walsh transforms at successive cuts of the label."""

    def __init__(self, operand: np.ndarray) -> None:
        self.d = len(operand)
        require(operand.shape == (self.d,) and self.d >= 2 and self.d & (self.d - 1) == 0, "dimension")
        require(np.isrealobj(operand) and np.isfinite(operand).all(), "real operand")
        self.x = operand.astype(np.float64)
        weights = np.bitwise_count(np.arange(self.d))
        self.phase = np.array([1, 1j, -1, -1j])[weights % 4]
        self.parity = 1 - 2 * (weights.astype(np.int8) % 2)
        self.layers: list[tuple[int, np.ndarray]] = []
        z = self.phase * self.x
        u = self.d // 2
        while u > 1:
            self.layers.append((u, z.copy().reshape(-1, 2, u)))
            butterfly(z, u)
            u //= 2

    def apply(self, y: np.ndarray) -> np.ndarray:
        require(y.shape == self.x.shape and np.isrealobj(y), "real input")
        z = self.phase * y
        total = np.zeros_like(z)
        for u, a in self.layers:
            b = z.reshape(-1, 2, u)
            c = total.reshape(-1, 2, u)
            p = self.parity[1:u]
            # The unique index divisible by u has low residue u modulo 2u.
            # The other two share a nonzero residue modulo u.
            for bit, sign in ((0, 1), (1, -1)):
                other = 1 - bit
                c[:, bit, 1:] += sign * p * (a[:, other, 1:] * b[:, 1, 0:1] - a[:, 1, 0:1] * b[:, other, 1:])
                c[:, 1, 0] += sign * np.sum(p * a[:, bit, 1:] * b[:, other, 1:], axis=1)
            butterfly(z, u)
            butterfly(total, u)
        for u, _ in reversed(self.layers):
            butterfly(total, u)
        out = (self.phase * total).real / (self.d // 2)
        out += self.x[0] * y + y[0] * self.x
        out[0] -= self.x @ y
        return out
