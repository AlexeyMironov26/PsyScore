def score(answers):
    # Define scales with their DA (direct) and NE (reverse) items
    scales = [
        {'name': 'physical', 'da': [1, 25, 33, 48, 55, 62, 68], 'ne': [9, 17, 41]},
        {'name': 'indirect', 'da': [2, 10, 18, 34, 42, 56, 63], 'ne': [26, 49]},
        {'name': 'irritation', 'da': [3, 19, 27, 43, 50, 57, 64, 72], 'ne': [11, 35, 69]},
        {'name': 'negativism', 'da': [4, 12, 20, 28], 'ne': [36]},
        {'name': 'resentment', 'da': [5, 13, 21, 29, 37, 51, 58], 'ne': [44]},
        {'name': 'suspicion', 'da': [6, 14, 22, 30, 38, 45, 52, 59], 'ne': [65, 70]},
        {'name': 'verbal', 'da': [7, 15, 23, 31, 46, 53, 60, 71, 73], 'ne': [39, 66, 74, 75]},
        {'name': 'guilt', 'da': [8, 16, 24, 32, 40, 47, 54, 61, 67], 'ne': []},
    ]

    # Initialize results dictionary
    results = {}

    # Calculate each scale score
    for scale in scales:
        name = scale['name']
        da = scale['da']
        ne = scale['ne']
        score = 0
        for i in da:
            score += answers[i - 1]
        for i in ne:
            score += (1 - answers[i - 1])  # Reverse scoring
        results[name] = score

    # Calculate derived indices
    aggression_index = results['physical'] + results['indirect'] + results['verbal']
    motivation_index = results['physical'] + results['irritation'] + results['verbal']
    hostility_index = results['resentment'] + results['suspicion']

    # Calculate level indicators
    def get_level(value, low, high):
        if value < low:
            return -1
        elif low <= value <= high:
            return 0
        else:
            return 1

    aggression_level = get_level(aggression_index, 19, 23)
    motivation_level = get_level(motivation_index, 19, 23)
    hostility_level = get_level(hostility_index, 6, 10)

    # Assemble final result
    return {
        'physical': results['physical'],
        'indirect': results['indirect'],
        'irritation': results['irritation'],
        'negativism': results['negativism'],
        'resentment': results['resentment'],
        'suspicion': results['suspicion'],
        'verbal': results['verbal'],
        'guilt': results['guilt'],
        'aggression_index': aggression_index,
        'motivation_index': motivation_index,
        'hostility_index': hostility_index,
        'aggression_level': aggression_level,
        'motivation_level': motivation_level,
        'hostility_level': hostility_level
    }
