def score(answers):
    scales = [
        # s1: items 0-5, reverse at index 5 (item 1.6)
        {'key': 's1', 'indices': [0, 1, 2, 3, 4, 5], 'reverse': [False, False, False, False, False, True]},
        # s2: items 6-11, no reverse
        {'key': 's2', 'indices': [6, 7, 8, 9, 10, 11], 'reverse': [False, False, False, False, False, False]},
        # s3: items 12-17, no reverse
        {'key': 's3', 'indices': [12, 13, 14, 15, 16, 17], 'reverse': [False, False, False, False, False, False]},
        # s4: items 18-23, no reverse
        {'key': 's4', 'indices': [18, 19, 20, 21, 22, 23], 'reverse': [False, False, False, False, False, False]},
        # s5: items 24-29, no reverse
        {'key': 's5', 'indices': [24, 25, 26, 27, 28, 29], 'reverse': [False, False, False, False, False, False]},
        # s6: items 30-35, reverse at index 35 (item 6.6)
        {'key': 's6', 'indices': [30, 31, 32, 33, 34, 35], 'reverse': [False, False, False, False, False, True]},
        # s7: items 36-41, reverse at index 41 (item 7.6)
        {'key': 's7', 'indices': [36, 37, 38, 39, 40, 41], 'reverse': [False, False, False, False, False, True]},
        # s8: items 42-47, no reverse
        {'key': 's8', 'indices': [42, 43, 44, 45, 46, 47], 'reverse': [False, False, False, False, False, False]},
        # s9: items 48-53, no reverse
        {'key': 's9', 'indices': [48, 49, 50, 51, 52, 53], 'reverse': [False, False, False, False, False, False]},
        # s10: items 54-59, reverse at index 59 (item 10.6)
        {'key': 's10', 'indices': [54, 55, 56, 57, 58, 59], 'reverse': [False, False, False, False, False, True]},
        # s11: items 60-65, reverse at index 65 (item 11.6)
        {'key': 's11', 'indices': [60, 61, 62, 63, 64, 65], 'reverse': [False, False, False, False, False, True]},
    ]
    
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
    
    result = {}
    exceeded = 0
    
    for scale in scales:
        key = scale['key']
        indices = scale['indices']
        reverse_flags = scale['reverse']
        total = 0
        
        for i, idx in enumerate(indices):
            answer = answers[idx]
            if reverse_flags[i]:
                # Reverse the score: 6 - answer
                score = 6 - answer
            else:
                score = answer
            total += score
        
        result[key] = total
        
        # Check if this scale's total exceeds the threshold
        if total > thresholds[key]:
            exceeded += 1
    
    result['n_exceeded'] = exceeded
    result['risk'] = 1 if exceeded >= 4 else 0
    
    return result
