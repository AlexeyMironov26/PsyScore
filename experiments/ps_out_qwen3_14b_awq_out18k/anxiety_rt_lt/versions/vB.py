def score(answers):
    # Ключ для оценки баллов (см. таблицу)
    key = [
        # Пункты 1–20 (РТ)
        [4, 3, 2, 1], [4, 3, 2, 1], [1, 2, 3, 4], [1, 2, 3, 4],
        [4, 3, 2, 1], [1, 2, 3, 4], [1, 2, 3, 4], [4, 3, 2, 1],
        [1, 2, 3, 4], [4, 3, 2, 1], [4, 3, 2, 1], [1, 2, 3, 4],
        [1, 2, 3, 4], [1, 2, 3, 4], [4, 3, 2, 1], [4, 3, 2, 1],
        [1, 2, 3, 4], [1, 2, 3, 4], [4, 3, 2, 1], [4, 3, 2, 1],
        # Пункты 21–40 (ЛТ)
        [4, 3, 2, 1], [1, 2, 3, 4], [1, 2, 3, 4], [1, 2, 3, 4],
        [1, 2, 3, 4], [4, 3, 2, 1], [4, 3, 2, 1], [1, 2, 3, 4],
        [1, 2, 3, 4], [4, 3, 2, 1], [1, 2, 3, 4], [1, 2, 3, 4],
        [1, 2, 3, 4], [1, 2, 3, 4], [1, 2, 3, 4], [4, 3, 2, 1],
        [1, 2, 3, 4], [1, 2, 3, 4], [4, 3, 2, 1], [1, 2, 3, 4],
    ]
    
    rt_sum = 0
    lt_sum = 0

    for i in range(40):
        ans = answers[i]
        if ans < 1 or ans > 4:
            continue  # Игнорируем некорректные ответы
        points = key[i][ans - 1]
        if i < 20:
            rt_sum += points
        else:
            lt_sum += points

    rt = rt_sum / 20
    lt = lt_sum / 20

    def get_level(score):
        if score <= 1.4:
            return 0
        elif 1.5 <= score <= 1.9:
            return 1
        elif 2.0 <= score <= 2.9:
            return 2
        elif 3.0 <= score <= 3.4:
            return 3
        elif score >= 3.5:
            return 4
        else:
            return 0  # Защитный случай

    return {
        'rt_sum': rt_sum,
        'lt_sum': lt_sum,
        'rt': rt,
        'lt': lt,
        'rt_level': get_level(rt),
        'lt_level': get_level(lt),
    }
