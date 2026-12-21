def score(answers):
    # Проверка длины входного списка согласно контракту
    if len(answers) != 116:
        raise ValueError("Input list must contain exactly 116 answers.")

    # Определение вопросов для каждой шкалы
    # Формат: (set of question_numbers, is_inverse)
    # question_numbers: 1-based indices
    # is_inverse: True for inverse scoring (6-x), False for direct (x)
    
    narco_direct = {1, 3, 4, 16, 19, 24, 26, 48, 50, 52, 54, 59, 76, 79, 80, 89, 91, 96, 97, 100, 107, 110, 116}
    narco_inverse = {2, 12, 29, 30, 41, 45, 53, 61, 65, 67, 69, 72, 77, 78, 81, 86, 112, 114}
    
    alcohol_direct = {3, 5, 14, 15, 16, 17, 19, 20, 24, 26, 30, 43, 48, 76, 79, 84, 91, 95, 97, 100, 107, 112, 113, 116}
    alcohol_inverse = {21, 29, 38, 41, 44, 64, 65, 67, 75, 77, 81}
    
    fanatic_direct = {4, 14, 33, 41, 47, 48, 58, 60, 62, 70, 71, 85, 86, 93, 94, 95, 100, 103, 112, 116}
    fanatic_inverse = {64}
    
    computer_direct = {1, 21, 22, 23, 37, 47, 48, 56, 60, 75, 78, 80, 81, 93, 94, 99, 101, 105, 109, 110, 116}
    computer_inverse = {14}

    def calculate_score(direct_set, inverse_set):
        total = 0
        for q in direct_set:
            val = answers[q - 1]
            total += val
        for q in inverse_set:
            val = answers[q - 1]
            total += (6 - val)
        return total

    # Подсчёт баллов по шкалам
    narco = calculate_score(narco_direct, narco_inverse)
    alcohol = calculate_score(alcohol_direct, alcohol_inverse)
    fanatic = calculate_score(fanatic_direct, fanatic_inverse)
    computer = calculate_score(computer_direct, computer_inverse)

    # Определение уровней по пороговым значениям
    # narco: 0 (<98), 1 (>=98), 2 (>=107), 3 (>=116)
    if narco < 98:
        narco_level = 0
    elif narco < 107:
        narco_level = 1
    elif narco < 116:
        narco_level = 2
    else:
        narco_level = 3

    # alcohol: 0 (<99), 1 (>=99), 2 (>=105), 3 (>=111)
    if alcohol < 99:
        alcohol_level = 0
    elif alcohol < 105:
        alcohol_level = 1
    elif alcohol < 111:
        alcohol_level = 2
    else:
        alcohol_level = 3

    # fanatic: 0 (<50), 1 (>=50), 2 (>=63), 3 (>=76)
    if fanatic < 50:
        fanatic_level = 0
    elif fanatic < 63:
        fanatic_level = 1
    elif fanatic < 76:
        fanatic_level = 2
    else:
        fanatic_level = 3

    # computer: 0 (<48), 1 (>=48), 2 (>=60), 3 (>=77)
    if computer < 48:
        computer_level = 0
    elif computer < 60:
        computer_level = 1
    elif computer < 77:
        computer_level = 2
    else:
        computer_level = 3

    return {
        'narco': narco,
        'alcohol': alcohol,
        'fanatic': fanatic,
        'computer': computer,
        'narco_level': narco_level,
        'alcohol_level': alcohol_level,
        'fanatic_level': fanatic_level,
        'computer_level': computer_level
    }
