def score(answers):
    # Определение шкал и их ключей
    # Шкала экстраверсии
    direct_extraversion = [1, 3, 8, 10, 13, 17, 22, 25, 27, 39, 44, 46, 49, 53, 56]
    reverse_extraversion = [5, 15, 20, 29, 32, 34, 37, 41, 51]
    
    # Шкала нейротизма
    direct_neuroticism = [2, 4, 7, 11, 14, 16, 19, 21, 23, 26, 28, 31, 33, 35, 38, 40, 43, 45, 47, 50, 52, 55, 57]
    
    # Шкала лжи
    direct_lie = [6, 24, 36]
    reverse_lie = [12, 18, 30, 42, 48]
    
    # Расчёт баллов
    extraversion = sum(answers[i-1] for i in direct_extraversion) + sum(1 for i in reverse_extraversion if answers[i-1] == 0)
    neuroticism = sum(answers[i-1] for i in direct_neuroticism)
    lie = sum(answers[i-1] for i in direct_lie) + sum(1 for i in reverse_lie if answers[i-1] == 0)
    
    return {
        'extraversion': extraversion,
        'neuroticism': neuroticism,
        'lie': lie
    }
