def score(answers):
    total = 0
    # Инверсные пункты: 4, 8, 12, 16, 18 (индексы 3, 7, 11, 15, 17)
    invert_indices = {3, 7, 11, 15, 17}
    for i in range(20):
        value = answers[i]
        if i in invert_indices:
            total += 3 - value
        else:
            total += value

    # Определение уровня
    if total <= 17:
        level = 0
    elif 18 <= total <= 26:
        level = 1
    elif 27 <= total <= 30:
        level = 2
    else:
        level = 3

    return {'total': total, 'level': level}
