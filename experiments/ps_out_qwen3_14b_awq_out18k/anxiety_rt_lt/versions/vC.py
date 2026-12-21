def score(answers):
    points_map = [
        [4, 3, 2, 1],  # 1
        [4, 3, 2, 1],  # 2
        [1, 2, 3, 4],  # 3
        [1, 2, 3, 4],  # 4
        [4, 3, 2, 1],  # 5
        [1, 2, 3, 4],  # 6
        [1, 2, 3, 4],  # 7
        [4, 3, 2, 1],  # 8
        [1, 2, 3, 4],  # 9
        [4, 3, 2, 1],  # 10
        [4, 3, 2, 1],  # 11
        [1, 2, 3, 4],  # 12
        [1, 2, 3, 4],  # 13
        [1, 2, 3, 4],  # 14
        [4, 3, 2, 1],  # 15
        [4, 3, 2, 1],  # 16
        [1, 2, 3, 4],  # 17
        [1, 2, 3, 4],  # 18
        [4, 3, 2, 1],  # 19
        [4, 3, 2, 1],  # 20
        [4, 3, 2, 1],  # 21
        [1, 2, 3, 4],  # 22
        [1, 2, 3, 4],  # 23
        [1, 2, 3, 4],  # 24
        [1, 2, 3, 4],  # 25
        [4, 3, 2, 1],  # 26
        [4, 3, 2, 1],  # 27
        [1, 2, 3, 4],  # 28
        [1, 2, 3, 4],  # 29
        [4, 3, 2, 1],  # 30
        [1, 2, 3, 4],  # 31
        [1, 2, 3, 4],  # 32
        [1, 2, 3, 4],  # 33
        [1, 2, 3, 4],  # 34
        [1, 2, 3, 4],  # 35
        [4, 3, 2, 1],  # 36
        [1, 2, 3, 4],  # 37
        [1, 2, 3, 4],  # 38
        [4, 3, 2, 1],  # 39
        [1, 2, 3, 4],  # 40
    ]
    rt_sum = 0
    lt_sum = 0
    for i in range(40):
        answer = answers[i]
        points = points_map[i][answer - 1]
        if i < 20:
            rt_sum += points
        else:
            lt_sum += points
    rt = rt_sum / 20
    lt = lt_sum / 20

    def get_level(score):
        if score >= 3.5:
            return 4
        elif score >= 3.0:
            return 3
        elif score >= 2.0:
            return 2
        elif score >= 1.5:
            return 1
        else:
            return 0

    rt_level = get_level(rt)
    lt_level = get_level(lt)

    return {
        'rt_sum': rt_sum,
        'lt_sum': lt_sum,
        'rt': rt,
        'lt': lt,
        'rt_level': rt_level,
        'lt_level': lt_level
    }
