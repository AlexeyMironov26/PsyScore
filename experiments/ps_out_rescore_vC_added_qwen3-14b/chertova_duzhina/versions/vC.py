def score(answers):
    psychotypes = [
        {'indices': [0, 13, 26, 39, 52, 65, 78, 91], 'key': 't01'},
        {'indices': [1, 14, 27, 40, 53, 66, 79, 92], 'key': 't02'},
        {'indices': [2, 15, 28, 41, 54, 67, 80, 93], 'key': 't03'},
        {'indices': [3, 16, 29, 42, 55, 68, 81, 94], 'key': 't04'},
        {'indices': [4, 17, 30, 43, 56, 69, 82, 95], 'key': 't05'},
        {'indices': [5, 18, 31, 44, 57, 70, 83, 96], 'key': 't06'},
        {'indices': [6, 19, 32, 45, 58, 71, 84, 97], 'key': 't07'},
        {'indices': [7, 20, 33, 46, 59, 72, 85, 98], 'key': 't08'},
        {'indices': [8, 21, 34, 47, 60, 73, 86, 99], 'key': 't09'},
        {'indices': [9, 22, 35, 48, 61, 74, 87, 100], 'key': 't10'},
        {'indices': [10, 23, 36, 49, 62, 75, 88, 101], 'key': 't11'},
        {'indices': [11, 24, 37, 50, 63, 76, 89, 102], 'key': 't12'},
        {'indices': [12, 25, 38, 51, 64, 77, 90, 103], 'key': 't13'},
    ]
    
    result = {}
    
    for p in psychotypes:
        key = p['key']
        indices = p['indices']
        total = sum(answers[i] for i in indices)
        result[key] = total
    
    for key in result:
        value = result[key]
        if value > 10:
            level = 2
        elif -10 <= value <= 10:
            level = 1
        else:
            level = 0
        l_key = 'l' + key[1:]
        result[l_key] = level
    
    return result
