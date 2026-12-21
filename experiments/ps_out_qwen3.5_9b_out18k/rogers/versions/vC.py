def score(answers):
    """
    Формализация методики диагностики социально-психологической адаптации (К. Роджерс, Р. Даймонд).
    Возвращает словарь с суммами баллов по шкалам, уровнями соответствия нормам взрослых и индексами.
    """
    # Проверка контракта
    if len(answers) != 101:
        raise ValueError("Ожидается список из 101 ответа.")
    
    # Преобразование списков пунктов (1-based) в индексы (0-based) для быстрого доступа
    # answers[i] соответствует пункту i+1
    _items = {
        'adapt_a': [4, 5, 9, 12, 15, 19, 22, 23, 26, 27, 29, 33, 35, 37, 41, 44, 47, 51, 53, 55, 61, 63, 67, 72, 74, 75, 78, 80, 88, 91, 94, 96, 97, 98],
        'adapt_b': [2, 6, 7, 13, 16, 18, 25, 28, 32, 36, 38, 40, 42, 43, 49, 50, 54, 56, 59, 60, 62, 64, 69, 71, 73, 76, 77, 83, 84, 86, 90, 95, 99, 100],
        'lie': [8, 34, 45, 48, 81, 82, 89, 92, 101],
        'self_a': [33, 35, 55, 67, 72, 74, 75, 80, 88, 94, 96],
        'self_b': [7, 59, 62, 65, 90, 95, 99],
        'others_a': [9, 14, 22, 26, 53, 97],
        'others_b': [2, 10, 21, 28, 40, 60, 76],
        'emotion_a': [23, 29, 30, 41, 44, 47, 78],
        'emotion_b': [6, 42, 43, 49, 50, 83, 85],
        'internal_a': [4, 5, 11, 12, 19, 27, 37, 51, 63, 68, 79, 91, 98],
        'internal_b': [25, 36, 52, 57, 70, 71, 73, 77],
        'dominance_a': [58, 61, 66],
        'dominance_b': [16, 32, 38, 69, 84, 87],
        'escapism': [17, 18, 54, 64, 86],
    }
    
    # Нормы для взрослых (min, max)
    # AMBIGUITY: В тексте "Зона неопределённости (нормы) для подростков приведена в отдельном столбце, для взрослых — в соседнем."
    # Интерпретация: используем столбец "Норма взрослых" для всех ключей lvl_*.
    _norms = {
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
        'escapism': (10, 20),
    }
    
    # Функция вычисления суммы по группе
    def calc_sum(group_name):
        return sum(answers[i - 1] for i in _items[group_name])
    
    # Функция определения уровня ( -1, 0, 1 )
    def get_level(val, min_val, max_val):
        if val < min_val:
            return -1
        if val > max_val:
            return 1
        return 0
    
    # Вычисление сумм
    sums = {
        'adapt_a': calc_sum('adapt_a'),
        'adapt_b': calc_sum('adapt_b'),
        'lie': calc_sum('lie'),
        'self_a': calc_sum('self_a'),
        'self_b': calc_sum('self_b'),
        'others_a': calc_sum('others_a'),
        'others_b': calc_sum('others_b'),
        'emotion_a': calc_sum('emotion_a'),
        'emotion_b': calc_sum('emotion_b'),
        'internal_a': calc_sum('internal_a'),
        'internal_b': calc_sum('internal_b'),
        'dominance_a': calc_sum('dominance_a'),
        'dominance_b': calc_sum('dominance_b'),
        'escapism': calc_sum('escapism'),
    }
    
    # Вычисление уровней
    levels = {}
    for key, (min_v, max_v) in _norms.items():
        levels[f'lvl_{key}'] = get_level(sums[key], min_v, max_v)
    
    # Вычисление индексов
    # AMBIGUITY: В формулах "100%" означает умножение на 100. Результат — число (float).
    # Обработка деления на ноль: если знаменатель равен 0, вернуть 0.
    idx_A = sums['adapt_a'] / (sums['adapt_a'] + sums['adapt_b']) * 100 if (sums['adapt_a'] + sums['adapt_b']) != 0 else 0
    idx_S = sums['self_a'] / (sums['self_a'] + sums['self_b']) * 100 if (sums['self_a'] + sums['self_b']) != 0 else 0
    idx_L = (1.2 * sums['others_a']) / (1.2 * sums['others_a'] + sums['others_b']) * 100 if (1.2 * sums['others_a'] + sums['others_b']) != 0 else 0
    idx_E = sums['emotion_a'] / (sums['emotion_a'] + sums['emotion_b']) * 100 if (sums['emotion_a'] + sums['emotion_b']) != 0 else 0
    idx_I = sums['internal_a'] / (sums['internal_a'] + 1.4 * sums['internal_b']) * 100 if (sums['internal_a'] + 1.4 * sums['internal_b']) != 0 else 0
    idx_D = (2 * sums['dominance_a']) / (2 * sums['dominance_a'] + sums['dominance_b']) * 100 if (2 * sums['dominance_a'] + sums['dominance_b']) != 0 else 0
    
    # Сборка результата
    result = {
        **sums,
        **levels,
        'idx_A': idx_A,
        'idx_S': idx_S,
        'idx_L': idx_L,
        'idx_E': idx_E,
        'idx_I': idx_I,
        'idx_D': idx_D,
    }
    
    return result
