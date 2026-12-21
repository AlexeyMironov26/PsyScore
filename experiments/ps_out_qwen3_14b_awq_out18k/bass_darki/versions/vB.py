def score(answers):
    scales = [
        # (scale_name, da_questions, net_questions)
        ('physical', [1, 25, 33, 48, 55, 62, 68], [9, 17, 41]),
        ('indirect', [2, 18, 34, 42, 56, 63], [10, 26, 49]),
        ('irritation', [3, 19, 27, 43, 50, 57, 64, 72], [11, 35, 69]),
        ('negativism', [4, 12, 20, 23, 36], []),
        ('resentment', [5, 13, 21, 29, 37, 51, 58], [44]),
        ('suspicion', [6, 14, 22, 30, 38, 45, 52, 59], [65, 70]),
        ('verbal', [7, 15, 23, 31, 46, 53, 60, 71, 73], [39, 74, 75]),
        ('guilt', [8, 16, 24, 32, 40, 47, 54, 61, 67], []),
    ]

    scores = {}
    for name, da, net in scales:
        da_sum = sum(answers[i - 1] for i in da)
        net_sum = sum(1 - answers[i - 1] for i in net)
        scores[name] = da_sum + net_sum

    aggression_index = scores['physical'] + scores['irritation'] + scores['verbal']
    hostility_index = scores['resentment'] + scores['suspicion']

    if 17 <= aggression_index <= 25:
        aggression_level = 0
    elif aggression_index < 17:
        aggression_level = -1
    else:
        aggression_level = 1

    result = {
        'physical': scores['physical'],
        'indirect': scores['indirect'],
        'irritation': scores['irritation'],
        'negativism': scores['negativism'],
        'resentment': scores['resentment'],
        'suspicion': scores['suspicion'],
        'verbal': scores['verbal'],
        'guilt': scores['guilt'],
        'aggression_index': aggression_index,
        'hostility_index': hostility_index,
        'aggression_level': aggression_level
    }

    return result
