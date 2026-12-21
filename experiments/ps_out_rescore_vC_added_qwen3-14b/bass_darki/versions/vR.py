def score(answers):
    # Define scales with their question numbers (1-based) and corresponding 0-based indexes
    scales = {
        'physical': [0, 24, 32, 47, 54, 61, 67],  # Questions 1,25,33,48,55,62,68
        'indirect': [1, 17, 33, 41, 55, 62],       # Questions 2,18,34,42,56,63
        'irritation': [2, 18, 26, 42, 49, 56, 63, 71],  # Questions 3,19,27,43,50,57,64,72
        'negativism': [3, 11, 19, 22, 35],         # Questions 4,12,20,23,36
        'resentment': [4, 12, 20, 28, 36, 50, 57],  # Questions 5,13,21,29,37,51,58
        'suspicion': [5, 13, 21, 29, 37, 44, 51, 58],  # Questions 6,14,22,30,38,45,52,59
        'verbal': [6, 14, 22, 30, 45, 52, 59, 71, 73],  # Questions 7,15,23,31,46,53,60,71,73
        'guilt': [7, 15, 23, 31, 39, 46, 53, 60, 66],   # Questions 8,16,24,32,40,47,54,61,67
    }

    # Calculate scores for each scale
    result = {}
    for key, indexes in scales.items():
        result[key] = sum(answers[i] for i in indexes)

    # Calculate aggression index (sum of physical, irritation, verbal)
    aggression_index = result['physical'] + result['irritation'] + result['verbal']
    result['aggression_index'] = aggression_index

    # Calculate hostility index (sum of resentment and suspicion)
    hostility_index = result['resentment'] + result['suspicion']
    result['hostility_index'] = hostility_index

    # Determine aggression level based on norm
    if 17 <= aggression_index <= 25:
        result['aggression_level'] = 0
    elif aggression_index < 17:
        result['aggression_level'] = -1
    else:
        result['aggression_level'] = 1

    return result
