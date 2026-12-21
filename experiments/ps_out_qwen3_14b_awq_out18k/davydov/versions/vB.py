def score(answers):
    # Define the indexes of items to be reversed
    reverse_indexes = {5, 28, 34, 41, 52, 59, 65}  # AMBIGUITY: The original text lists 7 items with (-), but the code uses 7 indexes

    # Define the item indexes for each scale (0-based)
    scales = [
        [0, 1, 2, 3, 4, 5],  # s1: 1.1-1.6
        [6, 7, 8, 9, 10, 11],  # s2: 2.1-2.6
        [12, 13, 14, 15, 16, 17],  # s3: 3.1-3.6
        [18, 19, 20, 21, 22, 23],  # s4: 4.1-4.6
        [24, 25, 26, 27, 28, 29],  # s5: 5.1-5.6
        [30, 31, 32, 33, 34, 35],  # s6: 6.1-6.6
        [36, 37, 38, 39, 40, 41],  # s7: 7.1-7.6
        [42, 43, 44, 45, 46, 47],  # s8: 8.1-8.6
        [48, 49, 50, 51, 52, 53],  # s9: 9.1-9.6
        [54, 55, 56, 57, 58, 59],  # s10: 10.1-10.6
        [60, 61, 62, 63, 64, 65],  # s11: 11.1-11.6
    ]

    # Thresholds for each scale from Table 3
    thresholds = {
        's1': 23, 's2': 23, 's3': 23, 's4': 21, 's5': 23,
        's6': 23, 's7': 23, 's8': 23, 's9': 23, 's10': 21, 's11': 23
    }

    # Calculate scores for each scale
    result = {}
    for i, scale in enumerate(scales):
        scale_key = f's{i+1}'
        total = 0
        for idx in scale:
            if idx in reverse_indexes:
                # Reverse the score: 1→5, 2→4, 3→3, 4→2, 5→1
                total += 6 - answers[idx]
            else:
                total += answers[idx]
        result[scale_key] = total

    # Count how many scales exceed the threshold
    n_exceeded = sum(1 for key in result if result[key] > thresholds[key])

    # Determine risk: 1 if ≥4 scales exceed threshold, else 0
    risk = 1 if n_exceeded >= 4 else 0

    # Add computed values to result
    result['n_exceeded'] = n_exceeded
    result['risk'] = risk

    return result
