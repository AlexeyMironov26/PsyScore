def score(answers):
    scales = [
        ('physical', [1, 25, 33, 48, 55, 62, 68], [9, 17, 41]),
        ('indirect', [2, 10, 18, 34, 42, 56, 63], [26, 49]),
        ('irritation', [3, 19, 27, 43, 50, 57, 64, 72], [11, 35, 69]),
        ('negativism', [4, 12, 20, 28], [36]),
        ('resentment', [5, 13, 21, 29, 37, 51, 58], [44]),
        ('suspicion', [6, 14, 22, 30, 38, 45, 52, 59], [65, 70]),
        ('verbal', [7, 15, 23, 31, 46, 53, 60, 71, 73], [39, 66, 74, 75]),
        ('guilt', [8, 16, 24, 32, 40, 47, 54, 61, 67], []),
    ]
    
    result = {}
    
    for name, da_items, no_items in scales:
        da_score = sum(answers[i-1] for i in da_items)
        no_score = sum(1 - answers[i-1] for i in no_items)
        result[name] = da_score + no_score
    
    result['aggression_index'] = result['physical'] + result['indirect'] + result['verbal']
    result['motivation_index'] = result['physical'] + result['irritation'] + result['verbal']
    result['hostility_index'] = result['resentment'] + result['suspicion']
    
    if result['aggression_index'] < 19:
        result['aggression_level'] = -1
    elif 19 <= result['aggression_index'] <= 23:
        result['aggression_level'] = 0
    else:
        result['aggression_level'] = 1
    
    if result['motivation_index'] < 19:
        result['motivation_level'] = -1
    elif 19 <= result['motivation_index'] <= 23:
        result['motivation_level'] = 0
    else:
        result['motivation_level'] = 1
    
    if result['hostility_index'] < 6:
        result['hostility_level'] = -1
    elif 6 <= result['hostility_index'] <= 10:
        result['hostility_level'] = 0
    else:
        result['hostility_level'] = 1
    
    return result
