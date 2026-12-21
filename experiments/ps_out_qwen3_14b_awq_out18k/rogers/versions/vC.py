def score(answers):
    item_groups = {
        'adapt_a': [4, 5, 9, 12, 15, 19, 22, 23, 26, 27, 29, 33, 35, 37, 41, 44, 47, 51, 53, 55, 61, 63, 67, 72, 74, 75, 78, 80, 88, 91, 94, 96, 97, 98],
        'adapt_b': [2, 6, 7, 13, 16, 18, 25, 28, 32, 36, 38, 40, 42, 43, 49, 50, 54, 56, 59, 60, 62, 64, 69, 71, 73, 76, 77, 83, 84, 86, 90, 95, 99, 100],
        'lie': [8, 34, 45, 48, 81, 82, 89, 92, 101],
        'self_a': [33, 35, 55, 67, 72, 74, 75, 80, 88, 94, 96],
        'self_b': [7, 59, 62, 65, 90, 95, 99],
        'others_a': [9, 14, 22, 26, 53, 97],
        'others_b': [2, 10, 21, 28, 40, 60, 76],
        'emotion_a': [23, 29, 30, 41, 44, 47, 78],
        'emotion_b': [6, 42, 43, 49, 50, 83, 85],
        'internal_a': [4, 5, 11, 12, 19, 27, 37, 51, 63, 68, 79, 91, 98],
        'internal_b': [25, 36, 52, 57, 70, 71, 73, 77],
        'dominance_a': [58, 61, 66],
        'dominance_b': [16, 32, 38, 69, 84, 87],
        'escapism': [17, 18, 54, 64, 86],
    }

    norms_adult = {
        'adapt_a': (68, 136),
        'adapt_b': (68, 136),
        'lie': (18, 36),
        'self_a': (22, 42),
        'self_b': (14, 28),
        'others_a': (12, 24),
        'others_b': (14, 28),
        'emotion_a': (14, 28),
        'emotion_b': (14, 28),
        'internal_a': (26, 52),
        'internal_b': (18, 36),
        'dominance_a': (6, 12),
        'dominance_b': (12, 24),
        'escapism': (10, 20),
    }

    results = {}
    for key in item_groups:
        total = 0
        for item in item_groups[key]:
            index = item - 1
            if 0 <= index < len(answers):
                total += answers[index]
        results[key] = total

    for key in norms_adult:
        lower, upper = norms_adult[key]
        value = results[key]
        if value < lower:
            results[f'lvl_{key}'] = -1
        elif lower <= value <= upper:
            results[f'lvl_{key}'] = 0
        else:
            results[f'lvl_{key}'] = 1

    adapt_a = results['adapt_a']
    adapt_b = results['adapt_b']
    results['idx_A'] = 0 if (adapt_a + adapt_b) == 0 else (adapt_a / (adapt_a + adapt_b)) * 100

    self_a = results['self_a']
    self_b = results['self_b']
    results['idx_S'] = 0 if (self_a + self_b) == 0 else (self_a / (self_a + self_b)) * 100

    numerator_l = 1.2 * self_a
    denominator_l = numerator_l + self_b
    results['idx_L'] = 0 if denominator_l == 0 else (numerator_l / denominator_l) * 100

    emotion_a = results['emotion_a']
    emotion_b = results['emotion_b']
    results['idx_E'] = 0 if (emotion_a + emotion_b) == 0 else (emotion_a / (emotion_a + emotion_b)) * 100

    internal_a = results['internal_a']
    internal_b = results['internal_b']
    denominator_i = internal_a + 1.4 * internal_b
    results['idx_I'] = 0 if denominator_i == 0 else (internal_a / denominator_i) * 100

    dominance_a = results['dominance_a']
    dominance_b = results['dominance_b']
    denominator_d = 2 * dominance_a + dominance_b
    results['idx_D'] = 0 if denominator_d == 0 else (2 * dominance_a / denominator_d) * 100

    final = {
        'adapt_a': results['adapt_a'],
        'adapt_b': results['adapt_b'],
        'lie': results['lie'],
        'self_a': results['self_a'],
        'self_b': results['self_b'],
        'others_a': results['others_a'],
        'others_b': results['others_b'],
        'emotion_a': results['emotion_a'],
        'emotion_b': results['emotion_b'],
        'internal_a': results['internal_a'],
        'internal_b': results['internal_b'],
        'dominance_a': results['dominance_a'],
        'dominance_b': results['dominance_b'],
        'escapism': results['escapism'],
        'lvl_adapt_a': results['lvl_adapt_a'],
        'lvl_adapt_b': results['lvl_adapt_b'],
        'lvl_lie': results['lvl_lie'],
        'lvl_self_a': results['lvl_self_a'],
        'lvl_self_b': results['lvl_self_b'],
        'lvl_others_a': results['lvl_others_a'],
        'lvl_others_b': results['lvl_others_b'],
        'lvl_emotion_a': results['lvl_emotion_a'],
        'lvl_emotion_b': results['lvl_emotion_b'],
        'lvl_internal_a': results['lvl_internal_a'],
        'lvl_internal_b': results['lvl_internal_b'],
        'lvl_dominance_a': results['lvl_dominance_a'],
        'lvl_dominance_b': results['lvl_dominance_b'],
        'lvl_escapism': results['lvl_escapism'],
        'idx_A': results['idx_A'],
        'idx_S': results['idx_S'],
        'idx_L': results['idx_L'],
        'idx_E': results['idx_E'],
        'idx_I': results['idx_I'],
        'idx_D': results['idx_D'],
    }

    return final
