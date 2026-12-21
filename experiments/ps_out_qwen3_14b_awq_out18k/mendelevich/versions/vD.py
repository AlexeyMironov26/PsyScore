# Константы для шкал
SCALES = {
    'narco': {
        'direct': [0, 2, 3, 15, 18, 23, 25, 47, 49, 51, 53, 58, 75, 78, 79, 88, 90, 95, 96, 99, 106, 109, 115],
        'reverse': [1, 11, 28, 29, 40, 44, 52, 60, 64, 66, 68, 71, 76, 77, 80, 85, 111, 113]
    },
    'alcohol': {
        'direct': [2, 4, 13, 14, 15, 16, 18, 19, 23, 25, 29, 42, 47, 75, 78, 83, 90, 94, 96, 99, 106, 111, 112, 115],
        'reverse': [20, 28, 37, 40, 43, 63, 64, 66, 74, 76, 80]
    },
    'fanatic': {
        'direct': [3, 13, 32, 40, 46, 47, 57, 59, 61, 69, 70, 84, 85, 92, 93, 94, 99, 102, 111, 115],
        'reverse': [63]
    },
    'computer': {
        'direct': [0, 20, 21, 22, 36, 46, 47, 55, 59, 74, 77, 79, 80, 92, 93, 98, 100, 104, 108, 109, 115],
        'reverse': [13]
    }
}

# Пороги для уровней
THRESHOLDS = {
    'narco': [98, 107, 116],
    'alcohol': [99, 105, 111],
    'fanatic': [50, 63, 76],
    'computer': [48, 60, 77]
}

def score(answers):
    # Вычисление баллов по шкалам
    narco_score = sum(answers[i] for i in SCALES['narco']['direct']) + sum(6 - answers[i] for i in SCALES['narco']['reverse'])
    alcohol_score = sum(answers[i] for i in SCALES['alcohol']['direct']) + sum(6 - answers[i] for i in SCALES['alcohol']['reverse'])
    fanatic_score = sum(answers[i] for i in SCALES['fanatic']['direct']) + sum(6 - answers[i] for i in SCALES['fanatic']['reverse'])
    computer_score = sum(answers[i] for i in SCALES['computer']['direct']) + sum(6 - answers[i] for i in SCALES['computer']['reverse'])

    # Определение уровней
    def get_level(score, thresholds):
        if score >= thresholds[2]:
            return 3
        elif score >= thresholds[1]:
            return 2
        elif score >= thresholds[0]:
            return 1
        else:
            return 0

    narco_level = get_level(narco_score, THRESHOLDS['narco'])
    alcohol_level = get_level(alcohol_score, THRESHOLDS['alcohol'])
    fanatic_level = get_level(fanatic_score, THRESHOLDS['fanatic'])
    computer_level = get_level(computer_score, THRESHOLDS['computer'])

    return {
        'narco': narco_score,
        'alcohol': alcohol_score,
        'fanatic': fanatic_score,
        'computer': computer_score,
        'narco_level': narco_level,
        'alcohol_level': alcohol_level,
        'fanatic_level': fanatic_level,
        'computer_level': computer_level
    }
