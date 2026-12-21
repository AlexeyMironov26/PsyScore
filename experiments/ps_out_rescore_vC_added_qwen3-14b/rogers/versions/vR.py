def score(answers):
    # Define item mappings for each scale (1-indexed item numbers)
    adapt_a_items = [4, 5, 9, 12, 15, 19, 22, 23, 26, 27, 29, 33, 35, 37, 41, 44, 47, 51, 53, 55, 61, 63, 67, 72, 74, 75, 78, 80, 88, 91, 94, 96, 97, 98]
    adapt_b_items = [2, 6, 7, 13, 16, 18, 25, 28, 32, 36, 38, 40, 42, 43, 49, 50, 54, 56, 59, 60, 62, 64, 69, 71, 73, 76, 77, 83, 84, 86, 90, 95, 99, 100]
    lie_items = [8, 34, 45, 48, 81, 82, 89, 92, 101]
    self_a_items = [33, 35, 55, 67, 72, 74, 75, 80, 88, 94, 96]
    self_b_items = [7, 59, 62, 65, 90, 95, 99]
    others_a_items = [9, 14, 22, 26, 53, 97]
    others_b_items = [2, 10, 21, 28, 40, 60, 76]
    emotion_a_items = [23, 29, 30, 41, 44, 47, 78]
    emotion_b_items = [6, 42, 43, 49, 50, 83, 85]
    internal_a_items = [4, 5, 11, 12, 19, 27, 37, 51, 63, 68, 79, 91, 98]
    internal_b_items = [25, 36, 52, 57, 70, 71, 73, 77]
    dominance_a_items = [58, 61, 66]
    dominance_b_items = [16, 32, 38, 69, 84, 87]
    escapism_items = [17, 18, 54, 64, 86]

    # Compute sums for each scale (0-based index conversion)
    adapt_a = sum(answers[i-1] for i in adapt_a_items)
    adapt_b = sum(answers[i-1] for i in adapt_b_items)
    lie = sum(answers[i-1] for i in lie_items)
    self_a = sum(answers[i-1] for i in self_a_items)
    self_b = sum(answers[i-1] for i in self_b_items)
    others_a = sum(answers[i-1] for i in others_a_items)
    others_b = sum(answers[i-1] for i in others_b_items)
    emotion_a = sum(answers[i-1] for i in emotion_a_items)
    emotion_b = sum(answers[i-1] for i in emotion_b_items)
    internal_a = sum(answers[i-1] for i in internal_a_items)
    internal_b = sum(answers[i-1] for i in internal_b_items)
    dominance_a = sum(answers[i-1] for i in dominance_a_items)
    dominance_b = sum(answers[i-1] for i in dominance_b_items)
    escapism = sum(answers[i-1] for i in escapism_items)

    # Compute levels for adult norms
    def get_level(score, low, high):
        if score < low:
            return -1
        elif low <= score <= high:
            return 0
        else:
            return 1

    lvl_adapt_a = get_level(adapt_a, 68, 136)
    lvl_adapt_b = get_level(adapt_b, 68, 136)
    lvl_lie = get_level(lie, 18, 36)
    lvl_self_a = get_level(self_a, 22, 42)
    lvl_self_b = get_level(self_b, 14, 28)
    lvl_others_a = get_level(others_a, 12, 24)
    lvl_others_b = get_level(others_b, 14, 28)
    lvl_emotion_a = get_level(emotion_a, 14, 28)
    lvl_emotion_b = get_level(emotion_b, 14, 28)
    lvl_internal_a = get_level(internal_a, 26, 52)
    lvl_internal_b = get_level(internal_b, 18, 36)
    lvl_dominance_a = get_level(dominance_a, 6, 12)
    lvl_dominance_b = get_level(dominance_b, 12, 24)
    lvl_escapism = get_level(escapism, 10, 20)

    # Compute indices
    def compute_index(numerator, denominator, factor=1.0):
        if denominator == 0:
            return 0
        return (numerator / denominator) * factor * 100

    idx_A = compute_index(adapt_a, adapt_a + adapt_b)
    idx_S = compute_index(self_a, self_a + self_b)
    idx_L = compute_index(1.2 * self_a, 1.2 * self_a + self_b)
    idx_E = compute_index(emotion_a, emotion_a + emotion_b)
    idx_I = compute_index(internal_a, internal_a + 1.4 * internal_b)
    idx_D = compute_index(2 * dominance_a, 2 * dominance_a + dominance_b)

    return {
        'adapt_a': adapt_a,
        'adapt_b': adapt_b,
        'lie': lie,
        'self_a': self_a,
        'self_b': self_b,
        'others_a': others_a,
        'others_b': others_b,
        'emotion_a': emotion_a,
        'emotion_b': emotion_b,
        'internal_a': internal_a,
        'internal_b': internal_b,
        'dominance_a': dominance_a,
        'dominance_b': dominance_b,
        'escapism': escapism,
        'lvl_adapt_a': lvl_adapt_a,
        'lvl_adapt_b': lvl_adapt_b,
        'lvl_lie': lvl_lie,
        'lvl_self_a': lvl_self_a,
        'lvl_self_b': lvl_self_b,
        'lvl_others_a': lvl_others_a,
        'lvl_others_b': lvl_others_b,
        'lvl_emotion_a': lvl_emotion_a,
        'lvl_emotion_b': lvl_emotion_b,
        'lvl_internal_a': lvl_internal_a,
        'lvl_internal_b': lvl_internal_b,
        'lvl_dominance_a': lvl_dominance_a,
        'lvl_dominance_b': lvl_dominance_b,
        'lvl_escapism': lvl_escapism,
        'idx_A': idx_A,
        'idx_S': idx_S,
        'idx_L': idx_L,
        'idx_E': idx_E,
        'idx_I': idx_I,
        'idx_D': idx_D
    }
