def score(answers):
    """
    Формализует методику опросника А. Басс и А. Дарки (на русском стандартизирован А.А. Хваном и др.).
    
    Args:
        answers (list[int]): Список ответов длины 75. answers[i-1] = 1 ("Да"), 0 ("Нет") для пункта i.
    
    Returns:
        dict: Словарь с результатами подсчёта.
    """
    
    # AMBIGUITY: В тексте есть противоречие относительно состава "Индекса агрессивности".
    # 1. "Физическая агрессия, косвенная агрессия, раздражение и вербальная агрессия вместе образуют суммарный индекс агрессивных реакций" (Шкалы 1, 2, 3, 7).
    # 2. "а индекс агрессивности (как прямой, так и мотивационной) включает в себя шкалы 1, 3, 7".
    # Ключ в выводе называется `aggression_index`. В соответствии с пунктом 2 (более специфичное определение для "Индекса агрессивности")
    # используется состав шкал 1, 3, 7. Шкала 2 (Косвенная) исключается из итогового индекса, хотя и входит в "суммарный индекс агрессивных реакций".
    
    # AMBIGUITY: В тексте норма враждебности указана как "6,5–7 плюс-минус 3".
    # Это интерпретируется как диапазон средних значений (6.5 до 7) с отклонением 3.
    # Центр нормы принят за среднее арифметическое: (6.5 + 7) / 2 = 6.75.
    # Диапазон нормы: [6.75 - 3, 6.75 + 3] = [3.75, 9.75].
    # Для целочисленных баллов норма: 4 <= score <= 9.
    # (Хотя в задаче требуется только aggression_level, для полноты картины норма враждебности вычисляется, но не возвращается в уровень).
    
    # Определение наборов вопросов для каждой шкалы
    # Формат: (yes_items, no_items)
    # Items are 1-based indices.
    
    scale_1 = ({1, 25, 33, 48, 55, 62, 68}, {9, 17, 41})
    scale_2 = ({2, 18, 34, 42, 56, 63}, {10, 26, 49})
    scale_3 = ({3, 19, 27, 43, 50, 57, 64, 72}, {11, 35, 69})
    scale_4 = ({4, 12, 20, 23, 36}, set())  # AMBIGUITY: В тексте нет списка "нет" для шкалы 4.
    scale_5 = ({5, 13, 21, 29, 37, 51, 58}, {44})
    scale_6 = ({6, 14, 22, 30, 38, 45, 52, 59}, {65, 70})
    scale_7 = ({7, 15, 23, 31, 46, 53, 60, 71, 73}, {39, 74, 75})
    scale_8 = ({8, 16, 24, 32, 40, 47, 54, 61, 67}, set())  # AMBIGUITY: В тексте нет списка "нет" для шкалы 8.
    
    # Обработка ответов
    # AMBIGUITY: Пункт 23 (спора) указан в обеих шкалах (4 и 7). Он учитывается в обеих.
    # AMBIGUITY: Пункт 72 (занудой) в шкале 3. Пункт 75 (соглашусь) в шкале 7 (ответ "нет").
    
    physical = 0
    indirect = 0
    irritation = 0
    negativism = 0
    resentment = 0
    suspicion = 0
    verbal = 0
    guilt = 0
    
    # Вычисляем баллы для каждой шкалы
    for i in range(1, 76):
        ans = answers[i-1]  # 1 for "Да", 0 for "Нет"
        
        # Шкала 1
        if i in scale_1[0]:
            physical += ans
        elif i in scale_1[1]:
            physical += (1 - ans)
            
        # Шкала 2
        if i in scale_2[0]:
            indirect += ans
        elif i in scale_2[1]:
            indirect += (1 - ans)
            
        # Шкала 3
        if i in scale_3[0]:
            irritation += ans
        elif i in scale_3[1]:
            irritation += (1 - ans)
            
        # Шкала 4
        if i in scale_4[0]:
            negativism += ans
        # Шкала 4 нет списка "нет"
            
        # Шкала 5
        if i in scale_5[0]:
            resentment += ans
        elif i in scale_5[1]:
            resentment += (1 - ans)
            
        # Шкала 6
        if i in scale_6[0]:
            suspicion += ans
        elif i in scale_6[1]:
            suspicion += (1 - ans)
            
        # Шкала 7
        if i in scale_7[0]:
            verbal += ans
        elif i in scale_7[1]:
            verbal += (1 - ans)
            
        # Шкала 8
        if i in scale_8[0]:
            guilt += ans
        # Шкала 8 нет списка "нет"
            
    # Индексы
    # AMBIGUITY: См. комментарий выше. Используется состав 1, 3, 7.
    aggression_index = physical + irritation + verbal
    
    # Индекс враждебности (5 и 6)
    hostility_index = resentment + suspicion
    
    # Уровень агрессивности
    # Норма: 21 +/- 4 -> [17, 25]
    if aggression_index < 17:
        aggression_level = -1
    elif aggression_index > 25:
        aggression_level = 1
    else:
        aggression_level = 0
        
    return {
        "physical": physical,
        "indirect": indirect,
        "irritation": irritation,
        "negativism": negativism,
        "resentment": resentment,
        "suspicion": suspicion,
        "verbal": verbal,
        "guilt": guilt,
        "aggression_index": aggression_index,
        "hostility_index": hostility_index,
        "aggression_level": aggression_level
    }
