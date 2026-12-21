def score(answers):
    """
    Формализует методику Басса–Дарки (75 пунктов).
    
    Параметры:
        answers (list[int]): Список из 75 элементов (0 или 1).
                            answers[i-1] = 1 для «Да», 0 для «Нет».
    
    Возвращает:
        dict: С результатами по шкалам и индексам.
    """
    # AMBIGUITY: В стандартной версии Басса-Дарки пункт 57 относится к физической агрессии,
    # но в предоставленной таблице (Обработка и ключ) он указан в Шкале 3 (Склонность к раздражению).
    # Пункт 49 также указан в Шкале 2 (Косвенная агрессия) вместо физической.
    # Пункт 56 также указан в Шкале 2.
    # Реализация строго следует предоставленной таблице.

    # Определение списков пунктов для каждой шкалы
    # Формат: (yes_items, no_items)
    # yes_items: пункты, где ответ «Да» (1) добавляет балл
    # no_items: пункты, где ответ «Нет» (0) добавляет балл
    
    scale_1_yes = [1, 25, 33, 48, 55, 62, 68]
    scale_1_no = [9, 17, 41]
    
    scale_2_yes = [2, 10, 18, 34, 42, 56, 63]
    scale_2_no = [26, 49]
    
    scale_3_yes = [3, 19, 27, 43, 50, 57, 64, 72]
    scale_3_no = [11, 35, 69]
    
    scale_4_yes = [4, 12, 20, 28]
    scale_4_no = [36]
    
    scale_5_yes = [5, 13, 21, 29, 37, 51, 58]
    scale_5_no = [44]
    
    scale_6_yes = [6, 14, 22, 30, 38, 45, 52, 59]
    scale_6_no = [65, 70]
    
    scale_7_yes = [7, 15, 23, 31, 46, 53, 60, 71, 73]
    scale_7_no = [39, 66, 74, 75]
    
    scale_8_yes = [8, 16, 24, 32, 40, 47, 54, 61, 67]
    scale_8_no = []

    def calc_scale(yes_list, no_list):
        pts = 0
        for i in range(1, 76):
            ans = answers[i-1]
            if i in yes_list:
                if ans == 1:
                    pts += 1
            elif i in no_list:
                if ans == 0:
                    pts += 1
        return pts

    # Расчет баллов по шкалам
    physical = calc_scale(scale_1_yes, scale_1_no)
    indirect = calc_scale(scale_2_yes, scale_2_no)
    irritation = calc_scale(scale_3_yes, scale_3_no)
    negativism = calc_scale(scale_4_yes, scale_4_no)
    resentment = calc_scale(scale_5_yes, scale_5_no)
    suspicion = calc_scale(scale_6_yes, scale_6_no)
    verbal = calc_scale(scale_7_yes, scale_7_no)
    guilt = calc_scale(scale_8_yes, scale_8_no)

    # Расчет индексов
    aggression_index = physical + indirect + verbal
    motivation_index = physical + irritation + verbal
    hostility_index = resentment + suspicion

    # Расчет уровней (Level)
    # Агрессия: 21 ± 2 -> 19-23
    if aggression_index < 19:
        aggression_level = -1
    elif aggression_index <= 23:
        aggression_level = 0
    else:
        aggression_level = 1

    # Мотивационная агрессия: 21 ± 2 -> 19-23
    if motivation_index < 19:
        motivation_level = -1
    elif motivation_index <= 23:
        motivation_level = 0
    else:
        motivation_level = 1

    # Враждебность: 8 ± 2 -> 6-10
    if hostility_index < 6:
        hostility_level = -1
    elif hostility_index <= 10:
        hostility_level = 0
    else:
        hostility_level = 1

    return {
        'physical': physical,
        'indirect': indirect,
        'irritation': irritation,
        'negativism': negativism,
        'resentment': resentment,
        'suspicion': suspicion,
        'verbal': verbal,
        'guilt': guilt,
        'aggression_index': aggression_index,
        'motivation_index': motivation_index,
        'hostility_index': hostility_index,
        'aggression_level': aggression_level,
        'motivation_level': motivation_level,
        'hostility_level': hostility_level
    }
