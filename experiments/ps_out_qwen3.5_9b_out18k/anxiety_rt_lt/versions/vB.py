# AMBIGUITY: The text defines ranges as "0,0-1,4", "1,5-1,9" etc., creating literal gaps (e.g., 1.4-1.5). 
# To ensure deterministic behavior without undefined states, the logic assigns values falling in the gap 
# to the upper category (e.g., 1.45 -> Level 1).
# AMBIGUITY: The prompt text describes a conclusion generation task ("По каждому ученику следует написать заключение"), 
# but the function contract only requires returning level codes. The conclusion generation logic is omitted.
# AMBIGUITY: Floating point comparison precision. Using standard float comparisons is sufficient for the 
# granularity of this test (step 0.05).

def score(answers):
    # Define the scoring key based on the provided table.
    # Index i corresponds to Item i+1.
    # Each row is [score_for_I, score_for_II, score_for_III, score_for_IV]
    key = [
        # Items 1-20: RT (State Anxiety)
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
        [4, 3, 2, 1], # 20
        # Items 21-40: LT (Trait Anxiety)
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
        [1, 2, 3, 4], # 40
    ]

    # Validate input length based on contract
    if len(answers) != 40:
        raise ValueError("Contract violation: answers must be a list of length 40.")

    rt_sum = 0
    lt_sum = 0

    # Process State Anxiety (Items 1-20)
    for i in range(20):
        alt = answers[i]
        # Ensure answer is within 1-4 range (implied by contract, but safe check)
        if 1 <= alt <= 4:
            rt_sum += key[i][alt - 1]
        else:
            raise ValueError(f"Invalid answer {alt} for item {i+1}. Must be 1-4.")

    # Process Trait Anxiety (Items 21-40)
    for i in range(20, 40):
        alt = answers[i]
        if 1 <= alt <= 4:
            lt_sum += key[i][alt - 1]
        else:
            raise ValueError(f"Invalid answer {alt} for item {i+1}. Must be 1-4.")

    # Calculate averages
    rt = rt_sum / 20.0
    lt = lt_sum / 20.0

    # Helper to determine level code based on text ranges
    # 0: 0.0-1.4, 1: 1.5-1.9, 2: 2.0-2.9, 3: 3.0-3.4, 4: 3.5-4.0
    def get_level(avg):
        if avg <= 1.4:
            return 0
        elif avg <= 1.9:
            return 1
        elif avg <= 2.9:
            return 2
        elif avg <= 3.4:
            return 3
        else:
            return 4

    rt_level = get_level(rt)
    lt_level = get_level(lt)

    return {
        "rt_sum": rt_sum,
        "lt_sum": lt_sum,
        "rt": rt,
        "lt": lt,
        "rt_level": rt_level,
        "lt_level": lt_level
    }
