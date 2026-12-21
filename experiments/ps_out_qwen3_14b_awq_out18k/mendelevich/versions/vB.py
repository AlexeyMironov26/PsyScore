def score(answers):
    # Шкала наркотической зависимости
    direct_narco = [1, 3, 4, 16, 19, 24, 26, 48, 50, 52, 54, 59, 76, 79, 80, 89, 91, 96, 97, 100, 107, 110, 116]
    reverse_narco = [2, 12, 29, 30, 41, 45, 53, 61, 65, 67, 69, 72, 77, 78, 81, 86, 112, 114]
    narco = sum(answers[i-1] for i in direct_narco) + sum(6 - answers[i-1] for i in reverse_narco)
    
    # Шкала алкогольной зависимости
    direct_alcohol = [3, 5, 14, 15, 16, 17, 19, 20, 24, 26, 30, 43, 48, 76, 79, 84, 91, 95, 97, 100, 107, 112, 113, 116]
    reverse_alcohol = [21, 29, 38, 41, 44, 64, 65, 67, 75, 77, 81]
    alcohol = sum(answers[i-1] for i in direct_alcohol) + sum(6 - answers[i-1] for i in reverse_alcohol)
    
    # Шкала спортивного/музыкального фанатизма
    direct_fanatic = [4, 14, 33, 41, 47, 48, 58, 60, 62, 70, 71, 85, 86, 93, 94, 95, 100, 103, 112, 116]
    reverse_fanatic = [64]
    fanatic = sum(answers[i-1] for i in direct_fanatic) + sum(6 - answers[i-1] for i in reverse_fanatic)
    
    # Шкала зависимости от компьютерных игр
    direct_computer = [1, 21, 22, 23, 37, 47, 48, 56, 60, 75, 78, 80, 81, 93, 94, 99, 101, 105, 109, 110, 116]
    reverse_computer = [14]
    computer = sum(answers[i-1] for i in direct_computer) + sum(6 - answers[i-1] for i in reverse_computer)
    
    # Определение уровней
    narco_level = 0
    if narco >= 116:
        narco_level = 3
    elif narco >= 107:
        narco_level = 2
    elif narco >= 98:
        narco_level = 1
    
    alcohol_level = 0
    if alcohol >= 111:
        alcohol_level = 3
    elif alcohol >= 105:
        alcohol_level = 2
    elif alcohol >= 99:
        alcohol_level = 1
    
    fanatic_level = 0
    if fanatic >= 76:
        fanatic_level = 3
    elif fanatic >= 63:
        fanatic_level = 2
    elif fanatic >= 50:
        fanatic_level = 1
    
    computer_level = 0
    if computer >= 77:
        computer_level = 3
    elif computer >= 60:
        computer_level = 2
    elif computer >= 48:
        computer_level = 1
    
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
