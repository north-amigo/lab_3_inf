from statistics import median
from time import perf_counter

# События: on - включить, off - выключить, temp - достигнута температура
EVENTS = ("on", "off", "temp")
DEMO = ("on", "temp", "temp", "off", "off", "on", "off", "on", "temp", "on", "off")

# Функция переходов (общая для обоих автоматов): (состояние, событие) -> состояние
DELTA = {
    ("OFF", "on"): "HEAT",  ("OFF", "off"): "OFF",  ("OFF", "temp"): "OFF",
    ("HEAT", "on"): "HEAT", ("HEAT", "off"): "OFF", ("HEAT", "temp"): "KEEP",
    ("KEEP", "on"): "KEEP", ("KEEP", "off"): "OFF", ("KEEP", "temp"): "KEEP",
}

# Мур: выход зависит только от состояния
MOORE_OUT = {
    "OFF": "Нагрев выключен",
    "HEAT": "Идет нагрев",
    "KEEP": "Поддержание температуры",
}

# Мили: выход зависит от состояния и события
NONE = "Нет действия"
MEALY_OUT = {
    ("OFF", "on"): "Включить нагрев",  ("OFF", "off"): NONE,  ("OFF", "temp"): NONE,
    ("HEAT", "on"): NONE, ("HEAT", "off"): "Выключить нагрев",
    ("HEAT", "temp"): "Сигнал и поддержание",
    ("KEEP", "on"): NONE, ("KEEP", "off"): "Выключить нагрев",
    ("KEEP", "temp"): "Продолжить поддержание",
}


def check_event(event):
    if event not in EVENTS:
        raise ValueError("Допустимые события: on, off, temp.")


class MooreMachine:
    def __init__(self):
        self.state = "OFF"

    def process(self, event):
        check_event(event)
        self.state = DELTA[(self.state, event)]

    def get_output(self):
        return MOORE_OUT[self.state]


class MealyMachine:
    def __init__(self):
        self.state = "OFF"

    def process(self, event):
        check_event(event)
        key = (self.state, event)
        self.state = DELTA[key]
        return MEALY_OUT[key]


def demo():
    moore, mealy = MooreMachine(), MealyMachine()
    print("Вариант 90. Умный чайник")
    print("Событие | Мур  | Выход Мура              | Мили | Выход Мили")
    for event in DEMO:
        moore.process(event)
        out_moore = moore.get_output()
        out_mealy = mealy.process(event)
        print(f"{event:7} | {moore.state:4} | {out_moore:23} | "
              f"{mealy.state:4} | {out_mealy}")


def run_moore(events):
    machine = MooreMachine()
    for event in events:
        machine.process(event)
        machine.get_output()


def run_mealy(events):
    machine = MealyMachine()
    for event in events:
        machine.process(event)


def benchmark():
    events = (DEMO * (10000 // len(DEMO) + 1))[:10000]
    times = {run_moore: [], run_mealy: []}
    for i in range(10):
        order = [run_moore, run_mealy]
        if i % 2:
            order.reverse()
        for run in order:
            start = perf_counter()
            run(events)
            times[run].append((perf_counter() - start) * 1000)
    t_moore, t_mealy = median(times[run_moore]), median(times[run_mealy])
    print("\n10 000 событий, медиана 10 запусков")
    print(f"Мур: {t_moore:.4f} мс. Мили: {t_mealy:.4f} мс.")
    print("Быстрее:", "Мур" if t_moore < t_mealy else "Мили")


# ---------- Машина Тьюринга ----------
# Лента: события n (включить), f (выключить), t (температура), "_" - пусто.
# Состояние головки = состояние чайника. В конце на ленту пишется итог:
# O - выключен, H - нагрев, K - поддержание.
SYM = {"n": "on", "f": "off", "t": "temp"}
NAME = {"OFF": "q_off", "HEAT": "q_heat", "KEEP": "q_keep"}
RESULT = {"OFF": "O", "HEAT": "H", "KEEP": "K"}
RULES = {}
for (st, ev), nxt in DELTA.items():
    letter = next(k for k, v in SYM.items() if v == ev)
    RULES[(NAME[st], letter)] = (letter, 1, NAME[nxt])      # писать то же, вправо
for st in NAME:
    RULES[(NAME[st], "_")] = (RESULT[st], 0, "halt")         # записать итог, стоп


def turing(word):
    tape, pos, state = list(word) + ["_"], 0, "q_off"
    while state != "halt":
        write, move, state = RULES[(state, tape[pos])]
        tape[pos] = write
        pos += move
        if pos == len(tape):
            tape.append("_")
    return "".join(tape).rstrip("_")


if __name__ == "__main__":
    demo()
    benchmark()
    print("\nМашина Тьюринга (лента -> лента после остановки)")
    for word in ("n", "nt", "ntf", "ntt", "fnttf", "nnt"):
        print(f"{word:6} -> {turing(word)}")
