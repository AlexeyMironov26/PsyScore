def score(answers):
    # Определение прямых и обратных пунктов
    direct_items = [0, 2, 3, 6, 7, 8, 9, 12, 14, 18]  # Пункты 1, 3, 4, 7, 8, 9, 10, 13, 15, 19
    reverse_items = [1, 4, 5, 10, 11, 13, 15, 16, 17, 19]  # Пункты 2, 5, 6, 11, 12, 14, 16, 17, 18, 20

    # Вычисление суммы прямых и обратных пунктов
    sum_direct = sum(answers[i] for i in direct_items)
    sum_reverse = sum(5 - answers[i] for i in reverse_items)

    ud = sum_direct + sum_reverse

    # Определение уровня депрессии
    if ud <= 50:
        level = 0
    elif 50 < ud < 59:
        level = 1
    elif 60 <= ud <= 69:
        level = 2
    elif ud > 70:
        level = 3
    else:
        level = -1

    return {
        'ud': ud,
        'level': level
    }
