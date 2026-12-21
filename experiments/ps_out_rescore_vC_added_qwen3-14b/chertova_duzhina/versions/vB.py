def score(answers):
    result = {}
    
    # Вычисление сумм для каждого психотипа
    for p in range(1, 14):
        indices = [(p - 1) + k * 13 for k in range(8)]
        total = sum(answers[i] for i in indices)
        key_t = f't{p:02d}'
        result[key_t] = total
    
    # Определение уровня акцентуации
    for p in range(1, 14):
        key_t = f't{p:02d}'
        total = result[key_t]
        if total > 10:
            level = 2
        elif -10 <= total <= 10:
            level = 1
        else:
            level = 0
        key_l = f'l{p:02d}'
        result[key_l] = level
    
    return result
