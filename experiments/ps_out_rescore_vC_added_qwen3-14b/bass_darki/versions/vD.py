def score(answers):
    # Define the scales with their indexes
    scales = {
        'physical': [0, 24, 32, 47, 54, 61, 67],
        'indirect': [1, 17, 33, 41, 55, 62],
        'irritation': [2, 18, 26, 42, 49, 56, 63, 71],
        'negativism': [3, 11, 19, 22, 35],
        'resentment': [4, 12, 20, 28, 36, 50, 57],
        'suspicion': [5, 13, 21, 29, 37, 44, 51, 58],
        'verbal': [6, 14, 22, 30, 45, 52, 59, 70, 72],
        'guilt': [7, 15, 23, 31, 39, 46, 53, 60, 66],
    }

    # Calculate each scale's score
    result = {}
    for key, indexes in scales.items():
        total = sum(answers[i] for i in indexes)
        result[key] = total

    # Calculate aggression index (sum of physical, irritation, verbal)
    aggression_index = result['physical'] + result['irritation'] + result['verbal']
    result['aggression_index'] = aggression_index

    # Calculate hostility index (sum of resentment and suspicion)
    hostility_index = result['resentment'] + result['suspicion']
    result['hostility_index'] = hostility_index

    # Determine aggression level
    if 17 <= aggression_index <= 25:
        result['aggression_level'] = 0
    elif aggression_index < 17:
        result['aggression_level'] = -1
    else:  # aggression_index > 25
        result['aggression_level'] = 1

    return result
