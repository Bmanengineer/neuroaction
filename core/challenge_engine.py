import random

TYPING_PHRASES = [
    "focus yields results",
    "discipline beats motivation",
    "earn your distraction",
    "the mind is a muscle",
    "one problem at a time",
    "stay sharp stay focused",
    "cognitive load builds strength",
    "train your brain daily",
    "delayed gratification wins",
]


class ChallengeEngine:
    def generate_batch(self, difficulty: str, count: int) -> list:
        """Returns list of challenge dicts with keys: type, display, answer."""
        if difficulty == "easy":
            return [self._math_easy() for _ in range(count)]

        math_gen = self._math_medium if difficulty == "medium" else self._math_hard
        pool = [math_gen, self._memory, self._typing]
        return [random.choice(pool)() for _ in range(count)]

    def _math_easy(self) -> dict:
        a, b = random.randint(1, 15), random.randint(1, 15)
        op = random.choice(["+", "-"])
        if op == "-":
            a, b = max(a, b), min(a, b)
        answer = a + b if op == "+" else a - b
        return {"type": "math", "display": f"{a} {op} {b} = ?", "answer": answer}

    def _math_medium(self) -> dict:
        op = random.choice(["x", "/", "+", "-"])
        if op == "x":
            a, b = random.randint(2, 12), random.randint(2, 12)
            return {"type": "math", "display": f"{a} x {b} = ?", "answer": a * b}
        elif op == "/":
            b = random.randint(2, 9)
            answer = random.randint(2, 12)
            return {"type": "math", "display": f"{b * answer} / {b} = ?", "answer": answer}
        elif op == "+":
            a, b = random.randint(15, 99), random.randint(15, 99)
            return {"type": "math", "display": f"{a} + {b} = ?", "answer": a + b}
        else:
            a = random.randint(20, 99)
            b = random.randint(5, a)
            return {"type": "math", "display": f"{a} - {b} = ?", "answer": a - b}

    def _math_hard(self) -> dict:
        style = random.randint(0, 2)
        if style == 0:
            a, b = random.randint(3, 15), random.randint(2, 9)
            c = random.randint(5, 25)
            op1 = random.choice(["x", "+"])
            op2 = random.choice(["+", "-"])
            mid = a * b if op1 == "x" else a + b
            if op2 == "+":
                return {"type": "math", "display": f"({a} {op1} {b}) + {c} = ?", "answer": mid + c}
            else:
                c = min(c, mid)
                return {"type": "math", "display": f"({a} {op1} {b}) - {c} = ?", "answer": mid - c}
        elif style == 1:
            base = random.randint(2, 6)
            exp = random.choice([2, 3])
            sup = "^2" if exp == 2 else "^3"
            return {"type": "math", "display": f"{base}{sup} = ?", "answer": base ** exp}
        else:
            a, b = random.randint(20, 99), random.randint(3, 9)
            return {"type": "math", "display": f"{a} mod {b} = ?", "answer": a % b}

    def _memory(self) -> dict:
        length = random.randint(4, 6)
        seq = [random.randint(1, 9) for _ in range(length)]
        display = "  -  ".join(str(n) for n in seq)
        answer = "".join(str(n) for n in seq)
        return {"type": "memory", "display": display, "answer": answer, "reveal_ms": 3500}

    def _typing(self) -> dict:
        phrase = random.choice(TYPING_PHRASES)
        return {"type": "typing", "display": phrase, "answer": phrase}
