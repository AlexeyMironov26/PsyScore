# AMBIGUITY: Thresholds "0,0-1,4" and "1,5-1,9" imply a gap between 1.4 and 1.5.
# Since scores are multiples of 0.05, 1.45 is possible (Sum 29).
# Implementation treats 1.45 as Level 1 (>= 1.5) as per standard range partitioning logic
# where 1.4 is the strict upper bound for Level 0.

# AMBIGUITY: Input validation (length 40) is assumed based on contract, but no explicit check to keep function pure/fast.
# AMBIGUITY: Float precision for division is exact for /20 with integer sums.

def score(answers):
    # Define scoring keys for each item (1-40)
    # RT items: 0-19, LT items: 20-39
    # Key is a list [score_for_I, score_for_II, score_for_III, score_for_IV]
    # Input answers[i] is 1-4.
    
    # RT Keys (Items 1-20)
    rt_keys = [
        [4, 3, 2, 1], # 1
        [4, 3, 2, 1], # 2
        [1, 2, 3, 4], # 3
        [1, 2, 3, 4], # 4
        [4, 3, 2, 1], # 5
        [1, 2, 3, 4], # 6
        [1, 2, 3, 4], # 7
        [4, 3, 2, 1], # 8
        [1, 2, 3, 4], # 9
        [4, 3, 2, 1], # 10
        [4, 3, 2, 1], # 11
        [1, 2, 3, 4], # 12
        [1, 2, 3, 4], # 13
        [1, 2, 3, 4], # 14
        [4, 3, 2, 1], # 15
        [4, 3, 2, 1], # 16
        [1, 2, 3, 4], # 17
        [1, 2, 3, 4], # 18
        [4, 3, 2, 1], # 19
        [4, 3, 2, 1]  # 20
    ]
    
    # LT Keys (Items 21-40)
    lt_keys = [
        [4, 3, 2, 1], # 21
        [1, 2, 3, 4], # 22
        [1, 2, 3, 4], # 23
        [1, 2, 3, 4], # 24
        [1, 2, 3, 4], # 25
        [4, 3, 2, 1], # 26
        [4, 3, 2, 1], # 27
        [1, 2, 3, 4], # 28
        [1, 2, 3, 4], # 29
        [4, 3, 2, 1], # 30
        [1, 2, 3, 4], # 31
        [1, 2, 3, 4], # 32
        [1, 2, 3, 4], # 33
        [1, 2, 3, 4], # 34
        [1, 2, 3, 4], # 35
        [4, 3, 2, 1], # 36
        [1, 2, 3, 4], # 37
        [1, 2, 3, 4], # 38
        [4, 3, 2, 1], # 39
        [1, 2, 3, 4]  # 40
    ]
    
    rt_sum = 0
    lt_sum = 0
    
    # Calculate RT Sum (Items 1-20, indices 0-19)
    for i in range(20):
        answer = answers[i]
        rt_sum += rt_keys[i][answer - 1]
        
    # Calculate LT Sum (Items 21-40, indices 20-39)
    for i in range(20, 40):
        answer = answers[i]
        lt_sum += lt_keys[i - 20][answer - 1]
        
    # Calculate averages
    rt = rt_sum / 20.0
    lt = lt_sum / 20.0
    
    # Determine levels based on text ranges
    # 0.0-1.4 -> 0
    # 1.5-1.9 -> 1
    # 2.0-2.9 -> 2
    # 3.0-3.4 -> 3
    # 3.5-4.0 -> 4
    
    def get_level(score):
        if score <= 1.4:
            return 0
        elif score <= 1.9:
            return 1
        elif score <= 2.9:
            return 2
        elif score <= 3.4:
            return 3
        else:
            return 4
            
    return {
        "rt_sum": rt_sum,
        "lt_sum": lt_sum,
        "rt": rt,
        "lt": lt,
        "rt_level": get_level(rt),
        "lt_level": get_level(lt)
    }
