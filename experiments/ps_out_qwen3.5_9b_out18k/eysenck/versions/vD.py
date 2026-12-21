# AMBIGUITY: Вопросы 9 и 54 присутствуют в тексте методики (57 вопросов), но отсутствуют в разделе "Ключ".
# В соответствии с буквальным прочтением, они не участвуют в подсчете баллов.

# Индексы вопросов (0-based) для каждой шкалы
# Extraversion:
# Direct Yes: 1, 3, 8, 10, 13, 17, 22, 25, 27, 39, 44, 46, 49, 53, 56
EXTRAVERSE_DIREC_YES = {0, 2, 7, 9, 12, 16, 21, 24, 26, 38, 43, 45, 48, 52, 55}
# Direct No: 5, 15, 20, 29, 32, 34, 37, 41, 51
EXTRAVERSE_DIREC_NO = {4, 14, 19, 28, 31, 33, 36, 40, 50}

# Neuroticism:
# Direct Yes: 2, 4, 7, 11, 14, 16, 19, 21, 23, 26, 28, 31, 33, 35, 38, 40, 43, 45, 47, 50, 52, 55, 57
NEURO_DIREC_YES = {1, 3, 6, 10, 13, 15, 18, 20, 22, 25, 27, 30, 32, 34, 37, 39, 42, 44, 46, 49, 51, 54, 56}

# Lie:
# Direct Yes: 6, 24, 36
LIE_DIREC_YES = {5, 23, 35}
# Direct No: 12, 18, 30, 42, 48
LIE_DIREC_NO = {11, 17, 29, 41, 47}


def score(answers):
    """
    Формализует методику опросника Айзенка (EPI-подобный).
    
    Args:
        answers (list): Список длины 57, где answers[i-1] — ответ на пункт №i.
                        1 — "Да", 0 — "Нет".
    
    Returns:
        dict: С баллами шкал extraversion, neuroticism, lie.
    """
    extraversion = 0
    neuroticism = 0
    lie = 0
    
    # Расчет Экстраверсии
    for idx in EXTRAVERSE_DIREC_YES:
        if idx < len(answers) and answers[idx] == 1:
            extraversion += 1
    for idx in EXTRAVERSE_DIREC_NO:
        if idx < len(answers) and answers[idx] == 0:
            extraversion += 1
            
    # Расчет Нейротизма
    for idx in NEURO_DIREC_YES:
        if idx < len(answers) and answers[idx] == 1:
            neuroticism += 1
            
    # Расчет Лжи
    for idx in LIE_DIREC_YES:
        if idx < len(answers) and answers[idx] == 1:
            lie += 1
    for idx in LIE_DIREC_NO:
        if idx < len(answers) and answers[idx] == 0:
            lie += 1
            
    return {
        'extraversion': extraversion,
        'neuroticism': neuroticism,
        'lie': lie
    }
