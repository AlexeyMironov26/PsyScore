def score(answers):
    # Прямые пункты (номера: 1,3,4,7,8,9,10,13,15,19)
    direct_indices = [0, 2, 3, 6, 7, 8, 9, 12, 14, 18]
    e_pr = sum(answers[i] for i in direct_indices)

    # Обратные пункты (номера: 2,5,6,11,12,14,16,17,18,20)
    inverse_indices = [1, 4, 5, 10, 11, 13, 15, 16, 17, 19]
    e_obr = sum(5 - answers[i] for i in inverse_indices)

    ud = e_pr + e_obr

    # Определение уровня
    if ud <= 50:
        level = 0
    elif 51 <= ud <= 58:
        level = 1
    elif 60 <= ud <= 69:
        level = 2
    elif ud >= 70:
        level = 3
    else:
        level = -1

    return {"ud": ud, "level": level}
