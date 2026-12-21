def score(answers):
    # Индексы утверждений, подлежащих обратному подсчету
    reversed_indices = [5, 16, 17]
    
    # Диапазоны индексов для каждой шкалы (начало, конец)
    scale_ranges = [
        (0, 5),   # s1: 1.1-1.6
        (6, 11),  # s2: 2.1-2.6
        (12, 17), # s3: 3.1-3.6
        (18, 23), # s4: 4.1-4.6
        (24, 29), # s5: 5.1-5.6
        (30, 35), # s6: 6.1-6.6
        (36, 41), # s7: 7.1-7.6
        (42, 47), # s8: 8.1-8.6
        (48, 53), # s9: 9.1-9.6
        (54, 59), # s10: 10.1-10.6
        (60, 65)  # s11: 11.1-11.6
    ]
    
    # Пороговые значения для каждой шкалы
    thresholds = {
        's1': 23,
        's2': 23,
        's3': 23,
        's4': 21,
        's5': 23,
        's6': 23,
        's7': 23,
        's8': 23,
        's9': 23,
        's10': 21,
        's11': 23
    }
    
    result = {
        's1': 0,
        's2': 0,
        's3': 0,
        's4': 0,
        's5': 0,
        's6': 0,
        's7': 0,
        's8': 0,
        's9': 0,
        's10': 0,
        's11': 0,
        'n_exceeded': 0,
        'risk': 0
    }
    
    # Вычисление суммы баллов для каждой шкалы
    for i, (start, end) in enumerate(scale_ranges):
        scale_key = f's{i+1}'
        total = 0
        for idx in range(start, end + 1):
            if idx in reversed_indices:
                # Обратный подсчет
                total += 6 - answers[idx]
            else:
                total += answers[idx]
        result[scale_key] = total
    
    # Проверка превышения порога
    for scale_key, threshold in thresholds.items():
        if result[scale_key] > threshold:
            result['n_exceeded'] += 1
    
    # Определение группы риска
    result['risk'] = 1 if result['n_exceeded'] >= 4 else 0
    
    return result
