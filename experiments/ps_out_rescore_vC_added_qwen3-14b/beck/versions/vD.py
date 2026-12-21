def score(answers):
    """
    Calculates the Beck Depression Inventory score based on the provided answers.
    
    Args:
        answers (list): A list of 13 integers, where each integer represents the score
                        for the corresponding group (0-3 for most groups, 0-2 for group 8).
    
    Returns:
        dict: A dictionary with keys 'total' (sum of scores) and 'level' (interpretation level).
    """
    total = sum(answers)
    
    if total <= 10:
        level = 0
    elif 11 <= total <= 19:
        level = -1  # AMBIGUITY: The text does not specify interpretation for 11–19
    elif 20 <= total <= 24:
        level = 1
    else:
        level = 2
    
    return {'total': total, 'level': level}
