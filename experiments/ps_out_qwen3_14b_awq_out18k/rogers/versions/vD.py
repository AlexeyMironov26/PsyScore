def score(answers):
    # Mapping of each group to the list of indices (0-based)
    GROUPS = {
        'adapt_a': [3, 4, 8, 11, 14, 18, 21, 26, 28, 32, 34, 36, 40, 43, 46, 50, 52, 54, 60, 62, 66, 71, 73, 74, 77, 79, 87, 90, 93, 95, 96, 97],
        'adapt_b': [1, 5, 6, 12, 15, 17, 24, 27, 31, 35, 37, 39, 41, 42, 48, 49, 53, 55, 58, 59, 61, 63, 67, 69, 72, 75, 79, 82, 89, 94, 98, 99, 100],
        'lie': [7, 33, 44, 47, 80, 81, 88, 91, 100],
        'self_a': [32, 34, 54, 66, 71, 73, 74, 79, 87, 93, 95],
        'self_b': [6, 58, 61, 64, 89, 94, 98],
        'others_a': [8, 13, 21, 25, 52, 96],
        'others_b': [1, 9, 20, 27, 39, 59, 75],
        'emotion_a': [22, 28, 29, 40, 43, 46, 77],
        'emotion_b': [5, 41, 42, 48, 49, 82, 84],
        'internal_a': [3, 4, 10, 11, 18, 26, 36, 50, 62, 67, 78, 90, 97],
        'internal_b': [24, 35, 51, 56, 69, 70, 72, 76],
        'dominance_a': [57, 60, 65],
        'dominance_b': [15, 31, 37, 68, 83, 86],
        'escapism': [16, 17, 53, 63, 85],
    }

    # Calculate sums for each group
    results = {}
    for key, indices in GROUPS.items():
        results[key] = sum(answers[i] for i in indices)

    # Norms for adult interpretation
    NORMS_ADULT = {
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

    # Compute levels based on norms
    for key in NORMS_ADULT:
        lower, upper = NORMS_ADULT[key]
        value = results[key]
        if value < lower:
            results[f'lvl_{key}'] = -1
        elif lower <= value <= upper:
            results[f'lvl_{key}'] = 0
        else:
            results[f'lvl_{key}'] = 1

    # Compute indices
    # Index A: (adapt_a / (adapt_a + adapt_b)) * 100
    a, b = results['adapt_a'], results['adapt_b']
    results['idx_A'] = (a / (a + b)) * 100 if a + b != 0 else 0

    # Index S: (self_a / (self_a + self_b)) * 100
    sa, sb = results['self_a'], results['self_b']
    results['idx_S'] = (sa / (sa + sb)) * 100 if sa + sb != 0 else 0

    # Index L: (1.2 * self_a) / (1.2 * self_a + self_b) * 100
    sa_L, sb_L = results['self_a'], results['self_b']
    denom_L = 1.2 * sa_L + sb_L
    results['idx_L'] = (1.2 * sa_L / denom_L) * 100 if denom_L != 0 else 0

    # Index E: (emotion_a / (emotion_a + emotion_b)) * 100
    ea, eb = results['emotion_a'], results['emotion_b']
    results['idx_E'] = (ea / (ea + eb)) * 100 if ea + eb != 0 else 0

    # Index I: (internal_a / (internal_a + 1.4 * internal_b)) * 100
    ia, ib = results['internal_a'], results['internal_b']
    denom_I = ia + 1.4 * ib
    results['idx_I'] = (ia / denom_I) * 100 if denom_I != 0 else 0

    # Index D: (2 * dominance_a) / (2 * dominance_a + dominance_b) * 100
    da, db = results['dominance_a'], results['dominance_b']
    denom_D = 2 * da + db
    results['idx_D'] = (2 * da / denom_D) * 100 if denom_D != 0 else 0

    # Required keys
    required_keys = [
        'adapt_a', 'adapt_b', 'lie', 'self_a', 'self_b',
        'others_a', 'others_b', 'emotion_a', 'emotion_b',
        'internal_a', 'internal_b', 'dominance_a', 'dominance_b', 'escapism',
        'lvl_adapt_a', 'lvl_adapt_b', 'lvl_lie', 'lvl_self_a', 'lvl_self_b',
        'lvl_others_a', 'lvl_others_b', 'lvl_emotion_a', 'lvl_emotion_b',
        'lvl_internal_a', 'lvl_internal_b', 'lvl_dominance_a', 'lvl_dominance_b', 'lvl_escapism',
        'idx_A', 'idx_S', 'idx_L', 'idx_E', 'idx_I', 'idx_D'
    ]

    return {key: results[key] for key in required_keys}
