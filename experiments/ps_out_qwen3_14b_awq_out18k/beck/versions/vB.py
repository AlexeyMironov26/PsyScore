def score(answers):
    """
    Вычисляет общий балл и уровень депрессии по опроснику Бека.
    
    Аргументы:
        answers (list): Список из 13 элементов, где каждый элемент — это
                        балл за ответ в группе (0, 1, 2, 3).
    
    Возвращает:
        dict: Словарь с ключами 'total' (общий балл) и 'level' (уровень депрессии).
    """
    total = sum(answers)
    if total <= 10:
        level = 0
    elif 11 <= total <= 19:
        level = -1
    elif 20 <= total <= 24:
        level = 1
    else:
        level = 2
    return {
        'total': total,
        'level': level
    }
