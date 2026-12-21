def score(answers):
    # Mapping of personality type to question indices (0-based)
    type_indices = {
        't01': [0, 13, 26, 39, 52, 65, 78, 91],
        't02': [1, 14, 27, 40, 53, 66, 79, 92],
        't03': [2, 15, 28, 41, 54, 67, 80, 93],
        't04': [3, 16, 29, 42, 55, 68, 81, 94],
        't05': [4, 17, 30, 43, 56, 69, 82, 95],
        't06': [5, 18, 31, 44, 57, 70, 83, 96],
        't07': [6, 19, 32, 45, 58, 71, 84, 97],
        't08': [7, 20, 33, 46, 59, 72, 85, 98],
        't09': [8, 21, 34, 47, 60, 73, 86, 99],
        't10': [9, 22, 35, 48, 61, 74, 87, 100],
        't11': [10, 23, 36, 49, 62, 75, 88, 101],
        't12': [11, 24, 37, 50, 63, 76, 89, 102],
        't13': [12, 25, 38, 51, 64, 77, 90, 103]
    }

    # Initialize result dictionary with personality type scores
    result = {}
    for key, indices in type_indices.items():
        total = sum(answers[i] for i in indices)
        result[key] = total

    # Calculate level for each personality type
    for t_key in result:
        total = result[t_key]
        l_key = 'l' + t_key[1:]
        if total > 10:
            result[l_key] = 2
        elif -10 <= total <= 10:
            result[l_key] = 1
        else:
            result[l_key] = 0

    return result
