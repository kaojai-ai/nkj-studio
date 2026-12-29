"""Three parallel performances. Each shot lasts one four-second signal cycle."""
SHOTS = {
    'Basic': [('Detected','LookAround'), ('Thinking','Think'), ('Complete','Celebrate')],
    'Mini': [('Thinking','Nod'), ('Complete','Present'), ('Detected','Listen')],
    'Full': [('Attention','Hello'), ('Processing','Think'), ('Steady','Wave')],
}
FRAME_COUNT = 96
# Orthographic size, camera target Z, horizontal center
SHOTS_CAMERA = {'Mini':(3.88,1.535,0), 'Full':(4.28,1.765,-.04), 'Basic':(3.41,1.51,.0)}
