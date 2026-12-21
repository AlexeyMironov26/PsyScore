def score(answers):
    # Определение шкал
    scales = [
        {'name': 'physical', 'da': [1,25,33,48,55,62,68], 'net': [9,17,41]},
        {'name': 'indirect', 'da': [2,10,18,34,42,56,63], 'net': [26,49]},
        {'name': 'irritation', 'da': [3,19,27,43,50,57,64,72], 'net': [11,35,69]},
        {'name': 'negativism', 'da': [4,12,20,28], 'net': [36]},
        {'name': 'resentment', 'da': [5,13,21,29,37,51,58], 'net': [44]},
        {'name': 'suspicion', 'da': [6,14,22,30,38,45,52,59], 'net': [65,70]},
        {'name': 'verbal', 'da': [7,15,23,31,46,53,60,71,73], 'net': [39,66,74,75]},
        {'name': 'guilt', 'da': [8,16,24,32,40,47,54,61,67], 'net': []}
    ]
    
    # Вычисление баллов для каждой шкалы
    results = {}
    for scale in scales:
        name = scale['name']
        da = scale['da']
        net = scale['net']
        score_da = sum(answers[i-1] for i in da)
        score_net = sum(1 - answers[i-1] for i in net)
        results[name] = score_da + score_net
    
    # Общие показатели
    results['aggression_index'] = results['physical'] + results['indirect'] + results['verbal']
    results['motivation_index'] = results['physical'] + results['irritation'] + results['verbal']
    results['hostility_index'] = results['resentment'] + results['suspicion']
    
    # Определение уровней
    # Агрессивность
    if results['aggression_index'] < 19:
        results['aggression_level'] = -1
    elif 19 <= results['aggression_index'] <= 23:
        results['aggression_level'] = 0
    else:
        results['aggression_level'] = 1
    
    # Мотивационная агрессия
    if results['motivation_index'] < 19:
        results['motivation_level'] = -1
    elif 19 <= results['motivation_index'] <= 23:
        results['motivation_level'] = 0
    else:
        results['motivation_level'] = 1
    
    # Враждебность
    if results['hostility_index'] < 6:
        results['hostility_level'] = -1
    elif 6 <= results['hostility_index'] <= 10:
        results['hostility_level'] = 0
    else:
        results['hostility_level'] = 1
    
    return results
