# AMBIGUITY: Введение методики упоминает только 2 шкалы, но контракт требует 4. Реализуем все 4 согласно таблицам и контракту.
# AMBIGUITY: Ввод и вывод не требуются, функция чистая. Валидация длины списка не производится, так как контракт гарантирует длину 116.
# AMBIGUITY: Вопросы, не входящие в таблицы шкал, игнорируются.

# AMBIGUITY: Пороги уровней интерпретации:
# Нарко: <98 (0), >=98 (1), >=107 (2), >=116 (3)
# Алкоголь: <99 (0), >=99 (1), >=105 (2), >=111 (3)
# Фанатизм: <50 (0), >=50 (1), >=63 (2), >=76 (3)
# Компьютер: <48 (0), >=48 (1), >=60 (2), >=77 (3)

# AMBIGUITY: Обратные вопросы переворачиваются по формуле 6 - answer.

# AMBIGUITY: Список вопросов для каждой шкалы взят строго из текста методики.

NARCO_DIRECT = {
    1, 3, 4, 16, 19, 24, 26, 48, 50, 52, 54, 59, 76, 79, 80, 89, 91, 96, 97, 100, 107, 110, 116
}
NARCO_REVERSE = {
    2, 12, 29, 30, 41, 45, 53, 61, 65, 67, 69, 72, 77, 78, 81, 86, 112, 114
}

ALCOHOL_DIRECT = {
    3, 5, 14, 15, 16, 17, 19, 20, 24, 26, 30, 43, 48, 76, 79, 84, 91, 95, 97, 100, 107, 112, 113, 116
}
ALCOHOL_REVERSE = {
    21, 29, 38, 41, 44, 64, 65, 67, 75, 77, 81
}

FANATIC_DIRECT = {
    4, 14, 33, 41, 47, 48, 58, 60, 62, 70, 71, 85, 86, 93, 94, 95, 100, 103, 112, 116
}
FANATIC_REVERSE = {
    64
}

COMPUTER_DIRECT = {
    1, 21, 22, 23, 37, 47, 48, 56, 60, 75, 78, 80, 81, 93, 94, 99, 101, 105, 109, 110, 116
}
COMPUTER_REVERSE = {
    14
}

# AMBIGUITY: Пороги уровней интерпретации
NARCO_THRESHOLDS = [98, 107, 116]
ALCOHOL_THRESHOLDS = [99, 105, 111]
FANATIC_THRESHOLDS = [50, 63, 76]
COMPUTER_THRESHOLDS = [48, 60, 77]

def score(answers):
    """
    Функция для подсчета баллов по методике В.Д. Менделевича.
    
    Args:
        answers (list): Список из 116 целых чисел (1-5), где answers[i-1] - ответ на пункт i.
        
    Returns:
        dict: Словарь с ключами 'narco', 'alcohol', 'fanatic', 'computer', 
              '_level' для каждой шкалы.
    """
    # AMBIGUITY: Предположим, что ответы валидны (1-5) и список длины 116 согласно контракту.
    
    # AMBIGUITY: Формула обратного кодирования: 6 - x
    def get_score(q_num, answer):
        if q_num in answers:
            return answer
        return 0  # Should not happen based on contract

    # AMBIGUITY: Подсчет баллов для каждой шкалы
    # AMBIGUITY: Вопросы суммируются независимо для каждой шкалы.
    
    narco_score = 0
    for q in NARCO_DIRECT:
        narco_score += answers[q - 1]
    for q in NARCO_REVERSE:
        narco_score += 6 - answers[q - 1]
        
    alcohol_score = 0
    for q in ALCOHOL_DIRECT:
        alcohol_score += answers[q - 1]
    for q in ALCOHOL_REVERSE:
        alcohol_score += 6 - answers[q - 1]
        
    fanatic_score = 0
    for q in FANATIC_DIRECT:
        fanatic_score += answers[q - 1]
    for q in FANATIC_REVERSE:
        fanatic_score += 6 - answers[q - 1]
        
    computer_score = 0
    for q in COMPUTER_DIRECT:
        computer_score += answers[q - 1]
    for q in COMPUTER_REVERSE:
        computer_score += 6 - answers[q - 1]
    
    # AMBIGUITY: Определение уровней склонности
    def determine_level(score, thresholds):
        # AMBIGUITY: 0 - ниже порога (< first), 1 - >= first, 2 - >= second, 3 - >= third
        if score < thresholds[0]:
            return 0
        elif score < thresholds[1]:
            return 1
        elif score < thresholds[2]:
            return 2
        else:
            return 3
            
    narco_level = determine_level(narco_score, NARCO_THRESHOLDS)
    alcohol_level = determine_level(alcohol_score, ALCOHOL_THRESHOLDS)
    fanatic_level = determine_level(fanatic_score, FANATIC_THRESHOLDS)
    computer_level = determine_level(computer_score, COMPUTER_THRESHOLDS)
    
    return {
        'narco': narco_score,
        'alcohol': alcohol_score,
        'fanatic': fanatic_score,
        'computer': computer_score,
        'narco_level': narco_level,
        'alcohol_level': alcohol_level,
        'fanatic_level': fanatic_level,
        'computer_level': computer_level
    }
