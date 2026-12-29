"""Shared camera and audio choices for the dialogue and reaction films."""
DIALOGUE = {'IntroThai':'TH','TaglineThai':'TH2','HelpThai':'TH3','IntroEnglish':'EN'}
REACTIONS = ['Sorry','Euphoria','Angry','Frightened']
CAMERA = {
    'Full': {**{k:(4.25,1.70,-.016) for k in DIALOGUE},
             **{k:(4.42,1.79,0) for k in REACTIONS}},
    'Mini': {**{k:(3.72,1.50,0) for k in DIALOGUE},
             **{k:(3.92,1.58,0) for k in REACTIONS}},
    'Basic': {**{k:(3.08,1.421,0) for k in DIALOGUE},
              **{k:(3.36,1.52,0) for k in REACTIONS}},
}
CAMERA['Mini']['Euphoria']=(4.0,1.66,0)
CAMERA['Full']['Euphoria']=(4.87,1.963,0)
CAMERA["Full"]["TaglineThai"]=(4.25,1.70,.11)
CAMERA["Full"]["IntroEnglish"]=(4.25,1.70,.015)
ANGLE = {'IntroThai':0,'HelpThai':-7,'TaglineThai':6,'IntroEnglish':-2}
