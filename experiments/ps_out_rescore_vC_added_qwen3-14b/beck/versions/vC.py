def score(answers):
    total = sum(answers)
    if total <= 10:
        level = 0
    elif 11 <= total <= 19:
        level = -1
    elif 20 <= total <= 24:
        level = 1
    else:
        level = 2
    return {'total': total, 'level': level}
