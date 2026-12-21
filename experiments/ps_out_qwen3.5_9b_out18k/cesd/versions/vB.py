def score(answers):
    """
    Вычисляет уровень депрессии по методике CES-D (A.B. Смулевич).
    
    Параметры:
        answers (list[int]): Список из 20 целых чисел (0-3), где answers[i] — ответ на пункт i+1.
    
    Возвращает:
        dict: С ключами 'total' (суммарный балл) и 'level' (0-3).
    """
    total = 0
    
    # Индексы пунктов (0-based), требующих обратного кодирования (score = 3 - answer)
    # В тексте только пункт 18 имеет инвертированную шкалу для негативного симптома
    # (0 = Практически все время грустно -> Высокая депрессия)
    inverted_indices = {17} 
    
    # Индексы пунктов, требующих прямого кодирования (score = answer)
    # Сюда входят все пункты, кроме 18.
    # Включая пункты 4, 8, 12, 16 (позитивные чувства), где шкала в тексте 
    # уже инвертирована (0=Всегда хорошо -> Низкая депрессия), поэтому подсчёт прямой.
    direct_indices = {i for i in range(20) if i not in inverted_indices}
    
    for i, answer in enumerate(answers):
        if i in direct_indices:
            total += answer
        elif i in inverted_indices:
            total += (3 - answer)
        else:
            # Это должно не произойти при корректном входе, но для безопасности
            total += answer
            
    # Определение уровня депрессии на основе суммарного балла
    if 0 <= total <= 17:
        level = 0
    elif 18 <= total <= 26:
        level = 1
    elif 27 <= total <= 30:
        level = 2
    else: # total >= 31
        level = 3
        
    return {"total": total, "level": level}
