def score(answers):
    """
    Функция для подсчета результатов методики диагностики социально-психологической адаптации
    (К. Роджерс, Р. Даймонд).
    
    Параметры:
        answers (list[int]): Список из 101 целого числа (0-6), где answers[i-1] — ответ на пункт №i.
    
    Возвращает:
        dict: Словарь с ключами сумм, уровней и индексов.
    """
    # AMBIGUITY: В таблице шкал указаны номера вопросов 1-101 (1-based).
    # Версия Y использует 0-based индексацию, что приводит к ошибкам.
    # Используем 1-based номера как в оригинальной методике.
    
    # AMBIGUITY: Некоторые вопросы входят в несколько шкал (например, №33 в "Адаптивность" и "Приятие себя").
    # Интерпретация: независимое суммирование баллов для каждой шкалы, как указано в таблице.
    
    # Определение наборов вопросов для каждой шкалы (номера 1-101)
    scales = {
        'adapt_a': {4, 5, 9, 12, 15, 19, 22, 23, 26, 27, 29, 33, 35, 37, 41, 44, 47, 51, 53, 55, 61, 63, 67, 72, 74, 75, 78, 80, 88, 91, 94, 96, 97, 98},
        'adapt_b': {2, 6, 7, 13, 16, 18, 25, 28, 32, 36, 38, 40, 42, 43, 49, 50, 54, 56, 59, 60, 62, 64, 69, 71, 73, 76, 77, 83, 84, 86, 90, 95, 99, 100},
        'lie': {8, 34, 45, 48, 81, 82, 89, 92, 101},
        'self_a': {33, 35, 55, 67, 72, 74, 75, 80, 88, 94, 96},
        'self_b': {7, 59, 62, 65, 90, 95, 99},
        'others_a': {9, 14, 22, 26, 53, 97},
        'others_b': {2, 10, 21, 28, 40, 60, 76},
        'emotion_a': {23, 29, 30, 41, 44, 47, 78},
        'emotion_b': {6, 42, 43, 49, 50, 83, 85},
        'internal_a': {4, 5, 11, 12, 19, 27, 37, 51, 63, 68, 79, 91, 98},
        'internal_b': {25, 36, 52, 57, 70, 71, 73, 77},
        'dominance_a': {58, 61, 66},
        'dominance_b': {16, 32, 38, 69, 84, 87},
        'escapism': {17, 18, 54, 64, 86}
    }
    
    # Нормы взрослых (min, max)
    norms = {
        'adapt_a': (68, 136),
        'adapt_b': (68, 136),
        'lie': (18, 36),
        'self_a': (22, 42),
        'self_b': (14, 28),
        'others_a': (12, 24),
        'others_b': (14, 28),
        'emotion_a': (14, 28),
        'emotion_b': (14, 28),
        'internal_a': (26, 52),
        'internal_b': (18, 36),
        'dominance_a': (6, 12),
        'dominance_b': (12, 24),
        'escapism': (10, 20)
    }
    
    # Подсчет сумм
    sums = {}
    for key, items in scales.items():
        sums[key] = sum(answers[i - 1] for i in items)
    
    # Подсчет уровней
    levels = {}
    for key, (min_val, max_val) in norms.items():
        s = sums[key]
        if s < min_val:
            levels[key] = -1
        elif s > max_val:
            levels[key] = 1
        else:
            levels[key] = 0
            
    # Подсчет индексов
    def calc_index(a, b, factor_a=1.0, factor_b=1.0):
        denom = factor_a * a + factor_b * b
        if denom == 0:
            return 0.0
        return (factor_a * a / denom) * 100.0
    
    idx_A = calc_index(sums['adapt_a'], sums['adapt_b'])
    idx_S = calc_index(sums['self_a'], sums['self_b'])
    idx_L = calc_index(sums['others_a'], sums['others_b'], factor_a=1.2, factor_b=1.0)
    idx_E = calc_index(sums['emotion_a'], sums['emotion_b'])
    idx_I = calc_index(sums['internal_a'], sums['internal_b'], factor_b=1.4)
    idx_D = calc_index(sums['dominance_a'], sums['dominance_b'], factor_a=2.0, factor_b=1.0)
    
    # Формирование результата
    return {
        'adapt_a': sums['adapt_a'],
        'adapt_b': sums['adapt_b'],
        'lie': sums['lie'],
        'self_a': sums['self_a'],
        'self_b': sums['self_b'],
        'others_a': sums['others_a'],
        'others_b': sums['others_b'],
        'emotion_a': sums['emotion_a'],
        'emotion_b': sums['emotion_b'],
        'internal_a': sums['internal_a'],
        'internal_b': sums['internal_b'],
        'dominance_a': sums['dominance_a'],
        'dominance_b': sums['dominance_b'],
        'escapism': sums['escapism'],
        'lvl_adapt_a': levels['adapt_a'],
        'lvl_adapt_b': levels['adapt_b'],
        'lvl_lie': levels['lie'],
        'lvl_self_a': levels['self_a'],
        'lvl_self_b': levels['self_b'],
        'lvl_others_a': levels['others_a'],
        'lvl_others_b': levels['others_b'],
        'lvl_emotion_a': levels['emotion_a'],
        'lvl_emotion_b': levels['emotion_b'],
        'lvl_internal_a': levels['internal_a'],
        'lvl_internal_b': levels['internal_b'],
        'lvl_dominance_a': levels['dominance_a'],
        'lvl_dominance_b': levels['dominance_b'],
        'lvl_escapism': levels['escapism'],
        'idx_A': idx_A,
        'idx_S': idx_S,
        'idx_L': idx_L,
        'idx_E': idx_E,
        'idx_I': idx_I,
        'idx_D': idx_D
    }
