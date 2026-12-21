# Константы для конфигурации опросника Басса–Дарки (75 пунктов)
# Шкалы определяются по таблице "Обработка и ключ" из методики.
# answers[i-1] соответствует пункту №i.
# 1 = "Да", 0 = "Нет".

# Словарь шкал: ключ - название шкалы (для ключей результата),
# значение - словарь с 'direct' (прямые пункты, +1 за "Да") и 'reverse' (обратные пункты, +1 за "Нет").
# Пункты указаны как 1-based индексы.
SCALE_CONFIG = {
    "physical": {
        "direct": [1, 25, 33, 48, 55, 62, 68],
        "reverse": [9, 17, 41]
    },
    "indirect": {
        "direct": [2, 10, 18, 34, 42, 56, 63],
        "reverse": [26, 49]
    },
    "irritation": {
        "direct": [3, 19, 27, 43, 50, 57, 64, 72],
        "reverse": [11, 35, 69]
    },
    "negativism": {
        "direct": [4, 12, 20, 28],
        "reverse": [36]
    },
    "resentment": {
        "direct": [5, 13, 21, 29, 37, 51, 58],
        "reverse": [44]
    },
    "suspicion": {
        "direct": [6, 14, 22, 30, 38, 45, 52, 59],
        "reverse": [65, 70]
    },
    "verbal": {
        "direct": [7, 15, 23, 31, 46, 53, 60, 71, 73],
        "reverse": [39, 66, 74, 75]
    },
    "guilt": {
        "direct": [8, 16, 24, 32, 40, 47, 54, 61, 67],
        "reverse": []
    }
}

# Ключи для составных показателей и уровней интерпретации
# AMBIGUITY: Интервал "21 ± 2" в тексте методики может трактоваться как 19-23, 
# но контракт явно уточняет границы (меньше 19, 19-23, больше 23), поэтому следует контракту.
AGGRESSION_THRESHOLD = 21
AGGRESSION_RANGE = 2
AGGRESSION_MIN = AGGRESSION_THRESHOLD - AGGRESSION_RANGE  # 19
AGGRESSION_MAX = AGGRESSION_THRESHOLD + AGGRESSION_RANGE  # 23

# AMBIGUITY: Интервал "8 ± 2" в тексте методики трактуется контрактом как 6-10.
HOSTILITY_THRESHOLD = 8
HOSTILITY_RANGE = 2
HOSTILITY_MIN = HOSTILITY_THRESHOLD - HOSTILITY_RANGE  # 6
HOSTILITY_MAX = HOSTILITY_THRESHOLD + HOSTILITY_RANGE  # 10

# Словарь для хранения промежуточных баллов шкал
SUB_SCALE_NAMES = [
    "physical", "indirect", "irritation", "negativism", 
    "resentment", "suspicion", "verbal", "guilt"
]

# Методика расчета:
# 1. Для каждого пункта в 'direct': балл += answers[item-1]
# 2. Для каждого пункта в 'reverse': балл += (1 - answers[item-1])
# 3. Составные: aggression_index (1+2+7), motivation_index (1+3+7), hostility_index (5+6)
# 4. Уровни: 
#    - aggression/motivation: -1 (<19), 0 (19-23), 1 (>23)
#    - hostility: -1 (<6), 0 (6-10), 1 (>10)

def score(answers):
    """
    Вычисляет показатели опросника Басса–Дарки.
    
    Аргументы:
        answers (list[int]): Список из 75 элементов (0 или 1).
    
    Возвращает:
        dict[str, int]: Словарь с результатами по всем шкалам и уровням.
    """
    
    # Проверка целостности входных данных (защита от индексации вне диапазона)
    # Контракт гарантирует длину 75, но проверка повышает надежность.
    if len(answers) != 75:
        # В соответствии с требованием точности: бросаем исключение, 
        # так как результат будет некорректен.
        raise ValueError(f"Invalid input length: expected 75, got {len(answers)}")
        
    # Дикт для хранения результатов
    results = {}
    
    # 1. Расчет баллов по базовым шкалам
    for scale_name in SUB_SCALE_NAMES:
        config = SCALE_CONFIG[scale_name]
        direct_items = config["direct"]
        reverse_items = config["reverse"]
        
        scale_score = 0
        
        # Прямые пункты
        for item_idx in direct_items:
            # item_idx 1-based, answers 0-based
            score_val = answers[item_idx - 1]
            scale_score += score_val
            
        # Обратные пункты
        for item_idx in reverse_items:
            # Если ответ "Нет" (0), это подтверждает шкалу, значит +1
            # Если ответ "Да" (1), это опровергает шкалу, значит +0
            score_val = 1 - answers[item_idx - 1]
            scale_score += score_val
            
        results[scale_name] = scale_score

    # 2. Расчет составных показателей (индексов)
    # aggression_index = 1 (physical) + 2 (indirect) + 7 (verbal)
    results["aggression_index"] = (
        results["physical"] + 
        results["indirect"] + 
        results["verbal"]
    )
    
    # motivation_index = 1 (physical) + 3 (irritation) + 7 (verbal)
    results["motivation_index"] = (
        results["physical"] + 
        results["irritation"] + 
        results["verbal"]
    )
    
    # hostility_index = 5 (resentment) + 6 (suspicion)
    results["hostility_index"] = (
        results["resentment"] + 
        results["suspicion"]
    )
    
    # 3. Расчет уровней (level classification)
    # AMBIGUITY: Границы интервалов включительно или нет определены контрактом.
    # aggression/motivation: <19 (-1), 19-23 (0), >23 (1)
    aggression_idx = results["aggression_index"]
    if aggression_idx < AGGRESSION_MIN:
        results["aggression_level"] = -1
    elif aggression_idx <= AGGRESSION_MAX:
        results["aggression_level"] = 0
    else:
        results["aggression_level"] = 1
        
    motivation_idx = results["motivation_index"]
    if motivation_idx < AGGRESSION_MIN:
        results["motivation_level"] = -1
    elif motivation_idx <= AGGRESSION_MAX:
        results["motivation_level"] = 0
    else:
        results["motivation_level"] = 1
        
    # hostility: <6 (-1), 6-10 (0), >10 (1)
    hostility_idx = results["hostility_index"]
    if hostility_idx < HOSTILITY_MIN:
        results["hostility_level"] = -1
    elif hostility_idx <= HOSTILITY_MAX:
        results["hostility_level"] = 0
    else:
        results["hostility_level"] = 1
        
    return results
