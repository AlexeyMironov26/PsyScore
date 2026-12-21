# Методика Басса–Дарки (75 пунктов)
# Точная реализация на основе таблицы "Обработка и ключ" из методики
# AMBIGUITY: В контракте явно указаны границы интервалов (19-23 для агрессии, 6-10 для враждебности),
# поэтому используем их напрямую, а не "21 ± 2" и "8 ± 2" как математические выражения.

def score(answers):
    """
    Вычисляет показатели опросника Басса–Дарки.
    
    Аргументы:
        answers (list[int]): Список из 75 элементов (0 или 1).
                            answers[i-1] — ответ на пункт №i.
                            1 = "Да", 0 = "Нет".
    
    Возвращает:
        dict[str, int]: Словарь с результатами по всем шкалам и уровням.
    """
    
    # Проверка целостности входных данных
    if len(answers) != 75:
        raise ValueError(f"Invalid input length: expected 75, got {len(answers)}")
    
    # Конфигурация шкал на основе таблицы "Обработка и ключ"
    # direct: пункты, где +1 при ответе 1 ("Да")
    # reverse: пункты, где +1 при ответе 0 ("Нет")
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
    
    # Инициализация словаря для накопления баллов по шкалам
    scores = {
        "physical": 0,
        "indirect": 0,
        "irritation": 0,
        "negativism": 0,
        "resentment": 0,
        "suspicion": 0,
        "verbal": 0,
        "guilt": 0
    }
    
    # Расчет баллов по базовым шкалам
    for scale_name, config in SCALE_CONFIG.items():
        direct_items = config["direct"]
        reverse_items = config["reverse"]
        
        # Прямые пункты: +1 за ответ 1 ("Да")
        for item_idx in direct_items:
            scores[scale_name] += answers[item_idx - 1]
        
        # Обратные пункты: +1 за ответ 0 ("Нет")
        for item_idx in reverse_items:
            scores[scale_name] += (1 - answers[item_idx - 1])
    
    # Расчет составных показателей
    # aggression_index = 1 (physical) + 2 (indirect) + 7 (verbal)
    aggression_index = (
        scores["physical"] + 
        scores["indirect"] + 
        scores["verbal"]
    )
    
    # motivation_index = 1 (physical) + 3 (irritation) + 7 (verbal)
    motivation_index = (
        scores["physical"] + 
        scores["irritation"] + 
        scores["verbal"]
    )
    
    # hostility_index = 5 (resentment) + 6 (suspicion)
    hostility_index = (
        scores["resentment"] + 
        scores["suspicion"]
    )
    
    # Расчет уровней (level classification)
    # aggression/motivation: интервал 21 ± 2, т.е. 19-23
    # -1: < 19, 0: 19-23, 1: > 23
    if aggression_index < 19:
        aggression_level = -1
    elif aggression_index <= 23:
        aggression_level = 0
    else:
        aggression_level = 1
        
    if motivation_index < 19:
        motivation_level = -1
    elif motivation_index <= 23:
        motivation_level = 0
    else:
        motivation_level = 1
        
    # hostility: интервал 8 ± 2, т.е. 6-10
    # -1: < 6, 0: 6-10, 1: > 10
    if hostility_index < 6:
        hostility_level = -1
    elif hostility_index <= 10:
        hostility_level = 0
    else:
        hostility_level = 1
        
    return {
        "physical": scores["physical"],
        "indirect": scores["indirect"],
        "irritation": scores["irritation"],
        "negativism": scores["negativism"],
        "resentment": scores["resentment"],
        "suspicion": scores["suspicion"],
        "verbal": scores["verbal"],
        "guilt": scores["guilt"],
        "aggression_index": aggression_index,
        "motivation_index": motivation_index,
        "hostility_index": hostility_index,
        "aggression_level": aggression_level,
        "motivation_level": motivation_level,
        "hostility_level": hostility_level
    }
