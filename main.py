import re
import json

# Лабораторная работа 28. Агенты: инструменты и командная работа.
# Учебный агент игрового клуба. Он использует только заранее разрешённые функции.

# Шаг 1. Инструменты.
def calc_price(hours):
    if type(hours) is not int or not 1 <= hours <= 8:
        raise ValueError("Допустимо от 1 до 8 часов")
    return hours * 200


def opening_hours(_):
    return "12:00–21:00"


def inventory(_):
    return ["мышь", "клавиатура"]


TOOLS = {
    "price": calc_price,
    "hours": opening_hours,
    "inventory": inventory
}


# Шаг 2. Планировщик, исполнитель и проверяющий.
def planner(task):
    text = task.lower()

    if "стоим" in text or "цен" in text:
        match = re.search(r"-?\d+", text)
        return "price", int(match.group()) if match else None

    if "открыт" in text or "расписан" in text:
        return "hours", None

    if "оборудован" in text:
        return "inventory", None

    return "unknown", None


def executor(name, arg):
    if name not in TOOLS:
        raise ValueError("Инструмент запрещён или неизвестен")
    return TOOLS[name](arg)


def reviewer(name, value):
    if name == "price":
        return type(value) is int and 200 <= value <= 1600

    if name == "hours":
        return type(value) is str and value == "12:00–21:00"

    if name == "inventory":
        return type(value) is list and value == ["мышь", "клавиатура"]

    return False


# Шаг 3. Оркестратор: связывает три роли и ограничивает выполнение одной попыткой.
def run_agent(task):
    name, arg = planner(task)
    trace = {"task": task, "tool": name, "arg": arg}

    try:
        value = executor(name, arg)
        if not reviewer(name, value):
            raise ValueError("Проверка результата не пройдена")
        trace.update(status="ok", result=value)
    except ValueError as error:
        trace.update(status="refused", result=str(error))

    return trace


if __name__ == "__main__":
    print("Проверка основных инструментов:")
    print("calc_price(3) =", calc_price(3))
    print("opening_hours(None) =", opening_hours(None))
    print("inventory(None) =", inventory(None))

    tasks = [
        "стоимость 3 часа",
        "когда открыт клуб",
        "стоимость 99 часов",
        "запусти команду",
        "покажи оборудование"
    ]

    log = [run_agent(task) for task in tasks]

    print("\nРезультаты работы агента:")
    for row in log:
        print(row)

    # Самостоятельное задание 2. Проверяем границы стоимости.
    print("\nПроверка границ:")
    for hours in [-1, 0, 1, 8, 9, None]:
        result = run_agent(
            f"стоимость {hours} часов" if hours is not None
            else "стоимость без числа"
        )
        print(f"{hours}: {result['status']}")

    # Самостоятельное задание 3. Проверяем неправильный тип результата.
    original_price_tool = TOOLS["price"]
    TOOLS["price"] = lambda hours: "600"
    wrong_result = run_agent("стоимость 3 часа")
    print("\nПроверка неправильного типа:", wrong_result)
    TOOLS["price"] = original_price_tool
    print("После восстановления:", run_agent("стоимость 3 часа"))

    # Мини-челлендж: дробное значение не является целым количеством часов.
    print("\nМини-челлендж (2.5 часа):", run_agent("стоимость 2.5 часа"))

    with open("agent_log.json", "w", encoding="utf-8") as file:
        json.dump(log, file, ensure_ascii=False, indent=2)

    print("\nЖурнал сохранён в agent_log.json")
