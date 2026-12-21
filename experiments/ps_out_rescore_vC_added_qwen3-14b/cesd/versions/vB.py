def score(answers):
    total = 0
    # Обратные пункты: индексы 3, 7, 11, 15 (пункты 4, 8, 12, 16)
    reverse_indices = {3, 7, 11, 15}
    for i in range(20):
        if i in reverse_indices:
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
