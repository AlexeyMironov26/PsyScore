def score(answers):
    # Define the scales
    # Narcotic
    narc_direct = [1,3,4,16,19,24,26,48,50,52,54,59,76,79,80,89,91,96,97,100,107,110,116]
    narc_reverse = [2,12,29,30,41,45,53,61,65,67,69,72,77,78,81,86,112,114]
    # Alcohol
    alco_direct = [3,5,14,15,16,17,19,20,24,26,30,43,48,76,79,84,91,95,97,100,107,112,113,116]
    alco_reverse = [21,29,38,41,44,64,65,67,75,77,81]
    # Fanatic
    fan_direct = [4,14,33,41,47,48,58,60,62,70,71,85,86,93,94,95,100,103,112,116]
    fan_reverse = [64]
    # Computer
    comp_direct = [1,21,22,23,37,47,48,56,60,75,78,80,81,93,94,99,101,105,109,110,116]
    comp_reverse = [14]

    # Calculate scores
    narc_score = 0
    for q in narc_direct:
        narc_score += answers[q-1]
    for q in narc_reverse:
        narc_score += 6 - answers[q-1]

    alco_score = 0
    for q in alco_direct:
        alco_score += answers[q-1]
    for q in alco_reverse:
        alco_score += 6 - answers[q-1]

    fan_score = 0
    for q in fan_direct:
        fan_score += answers[q-1]
    for q in fan_reverse:
        fan_score += 6 - answers[q-1]

    comp_score = 0
    for q in comp_direct:
        comp_score += answers[q-1]
    for q in comp_reverse:
        comp_score += 6 - answers[q-1]

    # Determine levels
    # Narcotic
    if narc_score >= 116:
        narc_level = 3
    elif narc_score >= 107:
        narc_level = 2
    elif narc_score >= 98:
        narc_level = 1
    else:
        narc_level = 0

    # Alcohol
    if alco_score >= 111:
        alco_level = 3
    elif alco_score >= 105:
        alco_level = 2
    elif alco_score >= 99:
        alco_level = 1
    else:
        alco_level = 0

    # Fanatic
    if fan_score >= 76:
        fan_level = 3
    elif fan_score >= 63:
        fan_level = 2
    elif fan_score >= 50:
        fan_level = 1
    else:
        fan_level = 0

    # Computer
    if comp_score >= 77:
        comp_level = 3
    elif comp_score >= 60:
        comp_level = 2
    elif comp_score >= 48:
        comp_level = 1
    else:
        comp_level = 0

    return {
        'narco': narc_score,
        'alcohol': alco_score,
        'fanatic': fan_score,
        'computer': comp_score,
        'narco_level': narc_level,
        'alcohol_level': alco_level,
        'fanatic_level': fan_level,
        'computer_level': comp_level
    }
