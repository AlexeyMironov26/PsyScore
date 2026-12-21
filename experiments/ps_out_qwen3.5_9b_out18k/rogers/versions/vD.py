# AMBIGUITY: Методика содержит пункты, входящие в несколько шкал (например, №33 в "Адаптивность" и "Приятие себя").
# Интерпретация: независимое суммирование баллов для каждой шкалы, как указано в таблице "Показатели и ключи".
# AMBIGUITY: В тексте нет указания на обратное кодирование (6-x) для шкал "б" (Дезадаптивность, Неприятие и т.д.).
# Интерпретация: используется прямая сумма баллов (0-6), где 6 означает высокую выраженность признака.

# AMBIGUITY: В таблице "Показатели и ключи" для шкал "Адаптивность" и "Дезадаптивность" указаны нормы 68-136.
# Интерпретация: для `lvl_adapt_a` и `lvl_adapt_b` используются эти границы.

# AMBIGUITY: Формула для "Приятие других" содержит коэффициент 1.2.
# Интерпретация: строго следует формуле `1.2·а / (1.2·а + б) · 100%`.

# AMBIGUITY: Формула для "Интернальность" содержит коэффициент 1.4 для "б".
# Интерпретация: строго следует формуле `а / (а + 1.4·б) · 100%`.

# AMBIGUITY: Формула для "Стремление к доминированию" содержит коэффициент 2 для "а".
# Интерпретация: строго следует формуле `2·а / (2·а + б) · 100%`.

# AMBIGUITY: В задании указано "Нормы указаны как допустимый диапазон суммы".
# Интерпретация: границы включены в норму (min <= score <= max).

def score(answers):
    """
    Функция расчета показателей методики диагностики социально-психологической адаптации (К. Роджерс, Р. Даймонд).
    
    Параметры:
        answers (list[int]): Список из 101 целого числа (0-6), где answers[i] — ответ на пункт i+1.
    
    Возвращает:
        dict: Словарь с суммами баллов, уровнями по нормам взрослых и рассчитанными индексами.
    """
    
    # --- Конфигурация шкал ---
    # Номера вопросов в 0-based индексе (1-й вопрос -> индекс 0)
    
    GROUPS = {
        'adapt_a': [3, 4, 8, 11, 14, 18, 21, 22, 25, 26, 28, 32, 34, 36, 40, 43, 46, 50, 52, 54, 60, 62, 66, 71, 73, 74, 77, 79, 87, 90, 93, 95, 96, 97, 97],
        'adapt_b': [1, 5, 6, 12, 15, 17, 24, 27, 31, 35, 37, 39, 41, 42, 48, 49, 53, 55, 58, 59, 61, 63, 68, 70, 72, 75, 76, 82, 83, 85, 89, 94, 98, 99],
        'lie': [7, 33, 44, 47, 80, 81, 88, 91, 100],
        'self_a': [32, 34, 54, 66, 71, 73, 74, 79, 87, 93, 95],
        'self_b': [6, 58, 61, 64, 89, 94, 98],
        'others_a': [8, 13, 21, 25, 52, 96],
        'others_b': [1, 9, 20, 27, 39, 59, 75],
        'emotion_a': [22, 28, 29, 40, 43, 46, 77],
        'emotion_b': [5, 41, 42, 48, 49, 82, 84],
        'internal_a': [3, 4, 10, 11, 18, 26, 36, 50, 62, 67, 78, 90, 97],
        'internal_b': [24, 35, 51, 56, 69, 70, 72, 76],
        'dominance_a': [57, 60, 65],
        'dominance_b': [15, 31, 37, 68, 83, 86],
        'escapism': [16, 17, 53, 63, 85]
    }
    
    # --- Нормы для взрослых (min, max) ---
    NORMS = {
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
    
    # --- Расчет сумм ---
    # Проверка длины ввода (контракт гарантирует 101, но для надежности)
    if len(answers) != 101:
        # В случае ошибки ввода возвращаем пустой словарь или словарь с нулями по ключам
        # Согласно контракту, input всегда корректен, но для устойчивости:
        return {k: 0 for k in GROUPS.keys()} + {
            'lvl_adapt_a': 0, 'lvl_adapt_b': 0, 'lvl_lie': 0,
            'lvl_self_a': 0, 'lvl_self_b': 0, 'lvl_others_a': 0,
            'lvl_others_b': 0, 'lvl_emotion_a': 0, 'lvl_emotion_b': 0,
            'lvl_internal_a': 0, 'lvl_internal_b': 0, 'lvl_dominance_a': 0,
            'lvl_dominance_b': 0, 'lvl_escapism': 0,
            'idx_A': 0, 'idx_S': 0, 'idx_L': 0, 'idx_E': 0, 'idx_I': 0, 'idx_D': 0
        }
    
    sums = {}
    for key, indices in GROUPS.items():
        # Сумма ответов по индексу списка (answers[i] соответствует вопросу i+1)
        # Номера в GROUPS уже 0-based индексы
        sums[key] = sum(answers[i] for i in indices)
    
    # --- Расчет уровней (lvl) ---
    # -1: ниже нормы, 0: в норме, 1: выше нормы
    levels = {}
    for key, (min_val, max_val) in NORMS.items():
        val = sums[key]
        if val < min_val:
            levels[key] = -1
        elif val > max_val:
            levels[key] = 1
        else:
            levels[key] = 0
    
    # --- Расчет индексов (idx) ---
    idx_A = 0.0 if (sums['adapt_a'] + sums['adapt_b']) == 0 else (sums['adapt_a'] / (sums['adapt_a'] + sums['adapt_b'])) * 100.0
    idx_S = 0.0 if (sums['self_a'] + sums['self_b']) == 0 else (sums['self_a'] / (sums['self_a'] + sums['self_b'])) * 100.0
    idx_L = 0.0 if (1.2 * sums['others_a'] + sums['others_b']) == 0 else (1.2 * sums['others_a'] / (1.2 * sums['others_a'] + sums['others_b'])) * 100.0
    idx_E = 0.0 if (sums['emotion_a'] + sums['emotion_b']) == 0 else (sums['emotion_a'] / (sums['emotion_a'] + sums['emotion_b'])) * 100.0
    idx_I = 0.0 if (sums['internal_a'] + 1.4 * sums['internal_b']) == 0 else (sums['internal_a'] / (sums['internal_a'] + 1.4 * sums['internal_b'])) * 100.0
    idx_D = 0.0 if (2 * sums['dominance_a'] + sums['dominance_b']) == 0 else (2 * sums['dominance_a'] / (2 * sums['dominance_a'] + sums['dominance_b'])) * 100.0
    
    # --- Сборка результата ---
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
