def score(answers):
    scales = {
        'physical': [1,25,33,48,55,62,68],
        'indirect': [2,18,34,42,56,63],
        'irritation': [3,19,27,43,50,57,64,72],
        'negativism': [4,12,20,23],
        'resentment': [5,13,21,29,37,51,58],
        'suspicion': [6,14,22,30,38,45,52,59],
        'verbal': [7,15,23,31,46,53,60,71,73],
        'guilt': [8,16,24,32,40,47,54,61,67]
    }
    result = {}
    for key, nums in scales.items():
        total = 0
        for num in nums:
            total += answers[num - 1]
        result[key] = total
    aggression_index = result['physical'] + result['irritation'] + result['verbal']
    hostility_index = result['resentment'] + result['suspicion']
    if 17 <= aggression_index <= 25:
        aggression_level = 0
    elif aggression_index < 17:
        aggression_level = -1
    else:
        aggression_level = 1
    result['aggression_index'] = aggression_index
    result['hostility_index'] = hostility_index
    result['aggression_level'] = aggression_level
    return result
