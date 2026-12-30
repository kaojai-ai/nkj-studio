"""One-stroke speech and four optional expressive performances.

Executed in the model generator after binding. Each control on the Eyes and
Smile bones drives a single shape. The control curves travel with the body
action, so selecting an ordinary action always restores a neutral expression.
"""
face_controls={}
for feature in objects:
    if not feature.data.shape_keys:
        continue
    owner=bones['Smile' if feature.name in ('Smile','Tongue') else 'Eyes']
    for key in feature.data.shape_keys.key_blocks[1:]:
        # KaoPan's tongue and mouth read the same set of keyed controls.
        if key.name not in face_controls:
            owner[key.name]=0.
            owner.id_properties_ui(key.name).update(min=0., max=1.,default=0.)
            face_controls[key.name]=owner
        else:
            assert face_controls[key.name]==owner
        driver=key.driver_add('value').driver
        driver.type='SUM'
        value=driver.variables.new()
        value.name='amount'
        value.type='SINGLE_PROP'
        value.targets[0].id=rig
        value.targets[0].data_path=owner.path_from_id()+'["'+key.name+'"]'

from voice import SOFT_KEYS, PAN_TRACKS, soft_samples

SPEECH=PAN_TRACKS if CAST=='KaoPan' else ('SpeakSoft',)
soft_demo=soft_samples(SOFT_KEYS['Speak'],96)

def pulse(t,begin,peak,finish):
    return smooth((t-begin)/(peak-begin))*smooth((finish-t)/(finish-peak))

def pan_talking(t):
    syllables=[
        (3,6,9,0,.92),(8,10,14,1,.71),(12,16,21,2,.92),
        (20,23,27,0,.72),(25,28,31,1,.84),(30,34,39,2,.81),
        (37,41,46,0,.85),(50,54,59,1,.88),(57,61,65,2,.96),
        (63,66,70,0,.76),(69,73,78,1,.91),(76,81,86,2,.82),
        (84,88,93,0,.75)]
    return [sum(scale*pulse(t,a,b,c) for a,b,c,k,scale in syllables if k==i) for i in range(3)]

recordings={}
for language in ('TH','TH2','TH3','EN'):
    timing=OUT/'Voice'/('Intro-'+language+'.json')
    if timing.exists():
        sheet=json.loads(timing.read_text())
        channel=sheet['kaoPan'] if CAST=='KaoPan' else sheet
        assert tuple(channel['controls'])==SPEECH
        recordings[sheet['action']]=channel['weights']

def face_values(action,u):
    if action in recordings:
        samples=recordings[action]
        return dict(zip(SPEECH,samples[round((len(samples)-1)*u)]))
    if action in ('Speak','Explain'):
        samples=pan_talking(u*96) if CAST=='KaoPan' else soft_demo[round(u*96)]
        return dict(zip(SPEECH,samples))
    if action not in ('Sorry','Angry','Euphoria','Frightened'):return {}
    # The reaction appears after the anticipation, holds, and releases once.
    start,on,off,finish={
        'Sorry':(.04,.24,.72,.94),'Angry':(.06,.21,.74,.94),
        'Euphoria':(.09,.26,.77,.93),'Frightened':(.05,.15,.63,.91)
    }[action]
    v=smooth((u-start)/(on-start))*smooth((finish-u)/(finish-off))
    eye,mouth={'Sorry':('Sorry','Concern'),'Angry':('Angry','Firm'),
               'Frightened':('Wide','Gasp'),'Euphoria':('Joy','Grin')}[action]
    values={eye+'.R':v,eye+'.L':v,mouth:v}
    if action=='Sorry':
        values['TearDrop']=smooth((u-.19)/.15)*smooth((.80-u)/.13)
    return values

def apply_face(action,u):
    values=face_values(action,u)
    for key,ctrl in face_controls.items():ctrl[key]=float(values.get(key,0))
    rig.update_tag()
