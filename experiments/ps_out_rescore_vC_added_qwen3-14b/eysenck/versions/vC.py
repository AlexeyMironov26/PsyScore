def score(answers):
    # Extraversion: sum of "yes" in [1,3,8,10,13,17,22,25,27,39,44,46,49,53,56] 
    # plus sum of "no" in [5,15,20,29,32,34,37,41,51]
    extraversion_yes = [1,3,8,10,13,17,22,25,27,39,44,46,49,53,56]
    extraversion_no = [5,15,20,29,32,34,37,41,51]
    extraversion_score = sum(answers[i-1] for i in extraversion_yes) + sum(1 - answers[i-1] for i in extraversion_no)
    
    # Neuroticism: sum of "yes" in [2,4,7,11,14,16,19,21,23,26,28,31,33,35,38,40,43,45,47,50,52,55,57]
    neuroticism_yes = [2,4,7,11,14,16,19,21,23,26,28,31,33,35,38,40,43,45,47,50,52,55,57]
    neuroticism_score = sum(answers[i-1] for i in neuroticism_yes)
    
    # Lie: sum of "yes" in [6,24,36] plus sum of "no" in [12,18,30,42,48]
    lie_yes = [6,24,36]
    lie_no = [12,18,30,42,48]
    lie_score = sum(answers[i-1] for i in lie_yes) + sum(1 - answers[i-1] for i in lie_no)
    
    return {
        'extraversion': extraversion_score,
        'neuroticism': neuroticism_score,
        'lie': lie_score
    }
