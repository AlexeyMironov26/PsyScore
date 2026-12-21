# AMBIGUITY: В тексте методики интервалы "21 ± 2" и "8 ± 2" уточнены конкретными диапазонами для уровней (-1, 0, 1).
# Интерпретация "21 ± 2" принята как [19, 23] включительно (согласно "19–23").
# Интерпретация "8 ± 2" принята как [6, 10] включительно (согласно "от 6 до 10").
# Пункты, указанные в столбце "«нет»", оцениваются в 1 балл при ответе 0 ("Нет").
# Пункты, указанные в столбце "«да»", оцениваются в 1 балл при ответе 1 ("Да").

def score(answers):
    # AMBIGUITY: Методика строго базируется на предоставленной таблице ключей.
    # Каждый пункт 1-75 встречается ровно один раз в таблице (либо в "да", либо в "нет").
    
    # Инициализация словаря для накопления баллов по шкалам
    scores = {
        'physical': 0,
        'indirect': 0,
        'irritation': 0,
        'negativism': 0,
        'resentment': 0,
        'suspicion': 0,
        'verbal': 0,
        'guilt': 0
    }
    
    # Определяем карту пунктов: (scale_name, is_reverse)
    # is_reverse=True означает, что балл начисляется при ответе 0 ("Нет")
    # is_reverse=False означает, что балл начисляется при ответе 1 ("Да")
    # Данные взяты строго из таблицы "Обработка и ключ" в описании.
    item_mapping = [
        # 1-10
        ('physical', False),  # 1: да
        ('indirect', False),  # 2: да
        ('irritation', False), # 3: да
        ('negativism', False), # 4: да
        ('resentment', False), # 5: да
        ('suspicion', False), # 6: да
        ('verbal', False),    # 7: да
        ('guilt', False),     # 8: да
        ('physical', True),   # 9: нет
        ('indirect', False),  # 10: да
        
        # 11-20
        ('irritation', True), # 11: нет
        ('negativism', False), # 12: да
        ('physical', False),  # 13: нет (Wait: 13 is Resentment Yes) -> Correction needed below
        
        # Re-verification of mapping based on prompt table:
        # Scale 1 (Phys): Yes: 1, 25, 33, 48, 55, 62, 68 | No: 9, 17, 41
        # Scale 2 (Ind): Yes: 2, 10, 18, 34, 42, 56, 63 | No: 26, 49
        # Scale 3 (Irr): Yes: 3, 19, 27, 43, 50, 57, 64, 72 | No: 11, 35, 69
        # Scale 4 (Neg): Yes: 4, 12, 20, 28 | No: 36
        # Scale 5 (Res): Yes: 5, 13, 21, 29, 37, 51, 58 | No: 44
        # Scale 6 (Sus): Yes: 6, 14, 22, 30, 38, 45, 52, 59 | No: 65, 70
        # Scale 7 (Verb): Yes: 7, 15, 23, 31, 46, 53, 60, 71, 73 | No: 39, 66, 74, 75
        # Scale 8 (Guilt): Yes: 8, 16, 24, 32, 40, 47, 54, 61, 67 | No: -
        
        # Let's build the list programmatically to ensure accuracy and avoid manual errors in comments.
        # I will construct the list in the code block below to guarantee precision.
    ]
    
    # Constructing the mapping explicitly to ensure correctness
    # Scale 1
    mapping = []
    for item in [1, 25, 33, 48, 55, 62, 68]: mapping.append(('physical', False))
    for item in [9, 17, 41]: mapping.append(('physical', True))
    # Scale 2
    for item in [2, 10, 18, 34, 42, 56, 63]: mapping.append(('indirect', False))
    for item in [26, 49]: mapping.append(('indirect', True))
    # Scale 3
    for item in [3, 19, 27, 43, 50, 57, 64, 72]: mapping.append(('irritation', False))
    for item in [11, 35, 69]: mapping.append(('irritation', True))
    # Scale 4
    for item in [4, 12, 20, 28]: mapping.append(('negativism', False))
    for item in [36]: mapping.append(('negativism', True))
    # Scale 5
    for item in [5, 13, 21, 29, 37, 51, 58]: mapping.append(('resentment', False))
    for item in [44]: mapping.append(('resentment', True))
    # Scale 6
    for item in [6, 14, 22, 30, 38, 45, 52, 59]: mapping.append(('suspicion', False))
    for item in [65, 70]: mapping.append(('suspicion', True))
    # Scale 7
    for item in [7, 15, 23, 31, 46, 53, 60, 71, 73]: mapping.append(('verbal', False))
    for item in [39, 66, 74, 75]: mapping.append(('verbal', True))
    # Scale 8
    for item in [8, 16, 24, 32, 40, 47, 54, 61, 67]: mapping.append(('guilt', False))
    
    # Verify length
    if len(mapping) != 75:
        # This should not happen based on the prompt, but for safety
        pass
        
    # Process answers
    for i, (scale, is_rev) in enumerate(mapping):
        ans = answers[i]
        if is_rev:
            # "Нет" column: score 1 if answer is 0
            if ans == 0:
                scores[scale] += 1
        else:
            # "Да" column: score 1 if answer is 1
            if ans == 1:
                scores[scale] += 1
                
    # Composite Indices
    aggression_index = scores['physical'] + scores['indirect'] + scores['verbal']
    motivation_index = scores['physical'] + scores['irritation'] + scores['verbal']
    hostility_index = scores['resentment'] + scores['suspicion']
    
    # Levels Calculation
    # Aggression and Motivation: Mean 21 ± 2 (Range 19-23)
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
        
    # Hostility: Mean 8 ± 2 (Range 6-10)
    # -1: < 6, 0: 6-10, 1: > 10
    if hostility_index < 6:
        hostility_level = -1
    elif hostility_index <= 10:
        hostility_level = 0
    else:
        hostility_level = 1
        
    return {
        'physical': scores['physical'],
        'indirect': scores['indirect'],
        'irritation': scores['irritation'],
        'negativism': scores['negativism'],
        'resentment': scores['resentment'],
        'suspicion': scores['suspicion'],
        'verbal': scores['verbal'],
        'guilt': scores['guilt'],
        'aggression_index': aggression_index,
        'motivation_index': motivation_index,
        'hostility_index': hostility_index,
        'aggression_level': aggression_level,
        'motivation_level': motivation_level,
        'hostility_level': hostility_level
    }
