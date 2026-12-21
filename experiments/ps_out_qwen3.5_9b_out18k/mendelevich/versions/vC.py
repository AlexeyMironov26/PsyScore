def score(answers):
    """
    Вычисляет баллы и уровни склонности к зависимому поведению по методике В.Д. Менделевича.
    
    Параметры:
        answers (list[int]): Список из 116 целых чисел (1-5), где answers[i-1] — ответ на утверждение №i.
    
    Возвращает:
        dict: Словарь с ключами 'narco', 'alcohol', 'fanatic', 'computer' (баллы) и '_level' (уровень 0-3).
    """
    # Проверка длины ввода
    if len(answers) != 116:
        raise ValueError("Входной список должен содержать ровно 116 ответов.")

    # Определение наборов вопросов для каждой шкалы
    # Прямые вопросы: балл = ответ
    # Обратные вопросы: балл = 6 - ответ
    
    narco_direct = {1, 3, 4, 16, 19, 24, 26, 48, 50, 52, 54, 59, 76, 79, 80, 89, 91, 96, 97, 100, 107, 110, 116}
    narco_reverse = {2, 12, 29, 30, 41, 45, 53, 61, 65, 67, 69, 72, 77, 78, 81, 86, 112, 114}
    
    alcohol_direct = {3, 5, 14, 15, 16, 17, 19, 20, 24, 26, 30, 43, 48, 76, 79, 84, 91, 95, 97, 100, 107, 112, 113, 116}
    alcohol_reverse = {21, 29, 38, 41, 44, 64, 65, 67, 75, 77, 81}
    
    fanatic_direct = {4, 14, 33, 41, 47, 48, 58, 60, 62, 70, 71, 85, 86, 93, 94, 95, 100, 103, 112, 116}
    fanatic_reverse = {64}
    
    computer_direct = {1, 21, 22, 23, 37, 47, 48, 56, 60, 75, 78, 80, 81, 93, 94, 99, 101, 105, 109, 110, 116}
    computer_reverse = {14}
    
    # Функция для подсчета баллов шкалы
    def calculate_scale(direct_set, reverse_set, answers):
        total = 0
        for q_num in direct_set:
            val = answers[q_num - 1]
            total += val
        for q_num in reverse_set:
            val = answers[q_num - 1]
            total += (6 - val)
        return total

    # Функция для определения уровня
    def get_level(score, thresholds):
        # thresholds: (below, level1_start, level2_start, level3_start)
        # 0: < level1_start
        # 1: >= level1_start
        # 2: >= level2_start
        # 3: >= level3_start
        if score < thresholds[0]:
            return 0
        elif score < thresholds[1]:
            return 1
        elif score < thresholds[2]:
            return 2
        else:
            return 3

    # Подсчет баллов
    narco_score = calculate_scale(narco_direct, narco_reverse, answers)
    alcohol_score = calculate_scale(alcohol_direct, alcohol_reverse, answers)
    fanatic_score = calculate_scale(fanatic_direct, fanatic_reverse, answers)
    computer_score = calculate_scale(computer_direct, computer_reverse, answers)
    
    # Определение уровней
    # Narco: <98 -> 0, >=98 -> 1, >=107 -> 2, >=116 -> 3
    narco_level = get_level(narco_score, (98, 107, 116))
    
    # Alcohol: <99 -> 0, >=99 -> 1, >=105 -> 2, >=111 -> 3
    alcohol_level = get_level(alcohol_score, (99, 105, 111))
    
    # Fanatic: <50 -> 0, >=50 -> 1, >=63 -> 2, >=76 -> 3
    fanatic_level = get_level(fanatic_score, (50, 63, 76))
    
    # Computer: <48 -> 0, >=48 -> 1, >=60 -> 2, >=77 -> 3
    computer_level = get_level(computer_score, (48, 60, 77))
    
    return {
        'narco': narco_score,
        'narco_level': narco_level,
        'alcohol': alcohol_score,
        'alcohol_level': alcohol_level,
        'fanatic': fanatic_score,
        'fanatic_level': fanatic_level,
        'computer': computer_score,
        'computer_level': computer_level
    }
