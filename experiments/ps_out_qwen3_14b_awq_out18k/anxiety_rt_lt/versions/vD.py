def score(answers):
    # Mapping of item numbers to points for each answer choice (1-4)
    item_points = {
        1: {1:4, 2:3, 3:2, 4:1},
        2: {1:4, 2:3, 3:2, 4:1},
        3: {1:1, 2:2, 3:3, 4:4},
        4: {1:1, 2:2, 3:3, 4:4},
        5: {1:4, 2:3, 3:2, 4:1},
        6: {1:1, 2:2, 3:3, 4:4},
        7: {1:1, 2:2, 3:3, 4:4},
        8: {1:4, 2:3, 3:2, 4:1},
        9: {1:1, 2:2, 3:3, 4:4},
        10: {1:4, 2:3, 3:2, 4:1},
        11: {1:4, 2:3, 3:2, 4:1},
        12: {1:1, 2:2, 3:3, 4:4},
        13: {1:1, 2:2, 3:3, 4:4},
        14: {1:1, 2:2, 3:3, 4:4},
        15: {1:4, 2:3, 3:2, 4:1},
        16: {1:4, 2:3, 3:2, 4:1},
        17: {1:1, 2:2, 3:3, 4:4},
        18: {1:1, 2:2, 3:3, 4:4},
        19: {1:4, 2:3, 3:2, 4:1},
        20: {1:4, 2:3, 3:2, 4:1},
        21: {1:4, 2:3, 3:2, 4:1},
        22: {1:1, 2:2, 3:3, 4:4},
        23: {1:1, 2:2, 3:3, 4:4},
        24: {1:1, 2:2, 3:3, 4:4},
        25: {1:1, 2:2, 3:3, 4:4},
        26: {1:4, 2:3, 3:2, 4:1},
        27: {1:4, 2:3, 3:2, 4:1},
        28: {1:1, 2:2, 3:3, 4:4},
        29: {1:1, 2:2, 3:3, 4:4},
        30: {1:4, 2:3, 3:2, 4:1},
        31: {1:1, 2:2, 3:3, 4:4},
        32: {1:1, 2:2, 3:3, 4:4},
        33: {1:1, 2:2, 3:3, 4:4},
        34: {1:1, 2:2, 3:3, 4:4},
        35: {1:1, 2:2, 3:3, 4:4},
        36: {1:4, 2:3, 3:2, 4:1},
        37: {1:1, 2:2, 3:3, 4:4},
        38: {1:1, 2:2, 3:3, 4:4},
        39: {1:4, 2:3, 3:2, 4:1},
        40: {1:1, 2:2, 3:3, 4:4},
    }

    # Calculate reactive (RT) and trait (LT) scores
    rt_sum = sum(item_points[i][answers[i-1]] for i in range(1, 21))
    lt_sum = sum(item_points[i][answers[i-1]] for i in range(21, 41))

    rt = rt_sum / 20
    lt = lt_sum / 20

    # Determine levels based on thresholds
    def get_level(score):
        if score <= 1.4:
            return 0
        elif 1.5 <= score <= 1.9:
            return 1
        elif 2.0 <= score <= 2.9:
            return 2
        elif 3.0 <= score <= 3.4:
            return 3
        elif 3.5 <= score <= 4.0:
            return 4
        else:
            return 4  # Fallback for scores beyond 4.0

    rt_level = get_level(rt)
    lt_level = get_level(lt)

    return {
        'rt_sum': rt_sum,
        'lt_sum': lt_sum,
        'rt': rt,
        'lt': lt,
        'rt_level': rt_level,
        'lt_level': lt_level,
    }
