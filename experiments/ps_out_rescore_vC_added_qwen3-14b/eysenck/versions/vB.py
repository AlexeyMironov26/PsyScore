def score(answers):
    # Шкала экстраверсии
    extraversion_yes = [0, 2, 7, 9, 12, 16, 21, 24, 26, 38, 43, 45, 48, 52, 55]
    extraversion_no = [4, 14, 19, 28, 31, 33, 36, 40, 50]
    extraversion = sum(answers[i] for i in extraversion_yes) + sum(1 for i in extraversion_no if answers[i] == 0)
    
    # Шкала нейротизма
    neuroticism_yes = [1, 3, 6, 10, 13, 15, 18, 20, 22, 25, 27, 30, 32, 34, 37, 39, 42, 44, 46, 49, 51, 54, 56]
    neuroticism = sum(answers[i] for i in neuroticism_yes)
    
    # Шкала лжи
    lie_yes = [5, 23, 35]
    lie_no = [11, 17, 29, 41, 47]
    lie = sum(answers[i] for i in lie_yes) + sum(1 for i in lie_no if answers[i] == 0)
    
    return {
        'extraversion': extraversion,
        'neuroticism': neuroticism,
        'lie': lie
    }
