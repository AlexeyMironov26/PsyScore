# Константы для определения инверсии пунктов
INVERTED_ITEMS = {
    4: True,
    8: True,
    12: True,
    16: True,
    18: True
}

# Константы для интерпретации баллов
INTERPRETATION_THRESHOLDS = {
    0: (0, 17),
    1: (18, 26),
    2: (27, 30),
    3: (31, float('inf'))
}

def score(answers):
    """
    Вычисляет общий балл по шкале CES-D и определяет уровень депрессии.
    
    Аргументы:
        answers (list): Список из 20 целых чисел (0-3), где answers[i-1] - ответ на пункт №i.
        
    Возвращает:
        dict: Словарь с ключами 'total' (общий балл) и 'level' (уровень депрессии).
    """
    # Проверка длины входного списка
    if len(answers) != 20:
        raise ValueError("Список ответов должен содержать ровно 20 элементов.")
    
    # Вычисление общего балла
    total = 0
    for i in range(1, 21):
        value = answers[i-1]
        # Инверсия, если пункт требует
        if i in INVERTED_ITEMS:
            value = 3 - value
        total += value
    
    # Определение уровня депрессии
    level = 0
    for key, (low, high) in INTERPRETATION_THRESHOLDS.items():
        if low <= total <= high:
            level = key
            break
    
    return {
        "total": total,
        "level": level
    }
