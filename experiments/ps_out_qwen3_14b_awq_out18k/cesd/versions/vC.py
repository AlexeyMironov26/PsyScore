def score(answers):
    # Обратные пункты (0-базисные индексы): 3, 7, 11, 15
    reverse_items = {3, 7, 11, 15}
    total = 0
    for i in range(20):
        if i in reverse_items:
            total += 3 - answers[i]
        else:
            total += answers[i]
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
