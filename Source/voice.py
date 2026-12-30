"""Direct the single-stroke smile by phrase. Keep KaoPan's original articulation."""
import json
import wave
from pathlib import Path
import numpy as np
from prepare_thai import TAKES

root=Path(__file__).resolve().parents[1]/'Voice'
RATE=24
PAN_TRACKS=('SpeakWide','SpeakSmall','SpeakDeep')
# Zero-based frames on the edited recordings. Even the shortest syllables
# belong to a larger arc. Holds at zero let the smile settle between lines.
SOFT_KEYS={
    'IntroThai': [(0,0),(8,.78),(17,0),(27,.88),(35,.21),(43,.75),
                  (50,.19),(57,.83),(64,.08),(74,.91),(84,0),(87,0)],
    'TaglineThai': [(0,0),(10,.92),(18,.16),(27,.77),(36,0),(38,0)],
    'HelpThai': [(0,0),(9,.77),(17,.18),(26,.87),(34,.23),(42,.72),
                 (49,.12),(57,.88),(65,.19),(73,.74),(79,.22),(85,.76),(93,0)],
    'IntroEnglish': [(0,0),(5,0),(15,.82),(24,.19),(33,.88),(42,.23),
                     (50,.76),(58,.12),(67,.83),(76,.24),(84,.91),(94,0),
                     (102,0),(112,.86),(121,.17),(130,.73),(139,.21),
                     (148,.85),(157,.15),(166,.71),(174,.17),(184,.9),
                     (193,.19),(202,.78),(212,0),(216,0)],
    'Speak': [(0,0),(2,0),(11,.81),(19,.15),(28,.73),(36,.18),(44,.9),
              (54,0),(57,0),(65,.78),(74,.17),(84,.88),(94,0),(96,0)]
}
SOFT_KEYS['Explain']=SOFT_KEYS['Speak']

def soft_samples(keys,frames):
    """Horizontal tangents with a third-interval handle at both ends."""
    assert keys[0]==(0,0) and keys[-1]==(frames,0)
    samples=[]
    for (a,y),(b,z) in zip(keys,keys[1:]):
        assert b>a and 0<=z<=1
        for frame in range(a,b):
            t=(frame-a)/(b-a)
            samples.append([round(y+(z-y)*t*t*(3-2*t),6)])
    return samples+[[0.0]]

def score(code,action,lines,beats):
    filename='Intro-'+code
    with wave.open(str(root/(filename+'.wav')),'rb') as wav:
        assert wav.getsampwidth()==2
        sr=wav.getframerate()
        signal=np.frombuffer(wav.readframes(wav.getnframes()),dtype='<i2').reshape(-1,wav.getnchannels()).mean(1)/32768
    n=round(len(signal)*RATE/sr)
    if code in TAKES:
        _, start_sample, frames, _ = TAKES[code]
        assert sr==48000 and frames==n and len(signal)==n*2000
        # Cues are marked on the original timeline for convenient re-trimming.
        offset=start_sample/sr
        lines=[(round(a-offset,4),round(b-offset,4),line) for a,b,line in lines]
        beats=[(t-offset*RATE,shape,amt) for t,shape,amt in beats]
    rms=np.array([np.sqrt(np.mean(chunk**2)) for chunk in np.array_split(signal,n)])
    intensity=np.clip((20*np.log10(rms+1e-6)+39)/23,0,1)
    strength=np.convolve(intensity,[.19,.51,.23,.07],mode='same')
    # Only KaoPan's mouth and tongue follow the individual vowel accents.
    marks=[(float(t),shape,float(amt)) for t,shape,amt in beats]
    weights=np.zeros((n+1,3))
    for f in range(n):
        for t,shape,amt in marks:
            span=2.75 if shape!='D' else 3.15
            distance=abs(f+.35-t)/span
            if distance>=1:continue
            s=1-distance*distance*(3-2*distance)
            weights[f,'WSD'.index(shape)]+=amt*s
        weights[f]*=(.58+.42*min(1.,strength[f]*1.36))
        weights[f]/=max(1.,weights[f].sum())
    weights[0]=0
    assert not weights[0].any() and not weights[n].any()
    out={'action':action,'fps':RATE,'frames':n,'duration':n/RATE,
         'sentences':[{'text':text,'start':start,'end':end} for start,end,text in lines],
         'controls':['SpeakSoft'],'weights':soft_samples(SOFT_KEYS[action],n),
         'kaoPan':{'controls':PAN_TRACKS,'weights':weights.round(5).tolist()}}
    (root/(filename+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    def stamp(t):
        ms=round(t*1000)
        return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
    sub='\n\n'.join(f'{k+1}\n{stamp(start)} --> {stamp(end)}\n{text}' for k,(start,end,text) in enumerate(lines))
    (root/(filename+'.srt')).write_text(sub+'\n')
    print(filename,n,'frames',len(SOFT_KEYS[action]),'smile keys')

if __name__=='__main__':
    score('TH','IntroThai',[(.61,1.16,'สวัสดีครับ'),(1.37,3.02,'ผมชื่อน้องเข้าใจ'),(3.16,3.98,'มีอะไรให้ช่วยครับ')],[
        # สวัสดีครับ
        (15,'S',.61),(18,'D',.97),(21,'W',.90),(23,'S',.57),(25,'D',.94),(27,'S',.60),
        # ผมชื่อ
        (33,'S',.88),(35,'D',.84),(38,'S',.70),(41,'W',.92),(44,'S',.85),(46,'W',.49),
        # น้องเข้าใจ
        (52,'S',.71),(55,'D',.99),(57,'S',.64),(59,'D',.85),(62,'S',.53),(65,'W',.97),(68,'D',.63),(70,'S',.42),
        # มีอะไรให้ช่วยครับ
        (76,'S',.57),(78,'W',.90),(80,'D',.85),(82,'W',.93),(85,'S',.82),(87,'D',.91),(90,'S',.81),(93,'D',.88)])
    score('TH2','TaglineThai',[(1.40,2.78,'ให้น้องเข้าใจช่วยนะครับ')],[
        (34,'S',.62),(36,'W',.89),(38,'S',.79),(40,'D',1),(43,'S',.55),(45,'D',.79),(48,'W',.98),
        (51,'D',.72),(54,'S',.98),(56,'D',1),(59,'W',.76),(61,'S',.75),(63,'D',.89),(65,'S',.50)])
    score('TH3','HelpThai',[(.69,2.46,'หากต้องการข้อมูลใด ๆ เพิ่มเติม'),
                            (2.51,4.35,'สามารถทักหาน้องได้ตลอดเวลาเลยนะครับ')],[
        (17,'S',.6),(19,'D',.85),(22,'S',.97),(24,'D',.9),(27,'W',.89),(30,'S',.81),
        (32,'D',.77),(35,'S',.91),(38,'W',.88),(40,'D',.89),(42,'S',.66),(44,'W',.98),
        (46,'S',.6),(49,'D',.80),(52,'W',.88),(55,'S',.92),(57,'D',.5),
        (61,'W',.89),(63,'S',.67),(66,'D',.96),(68,'S',.65),(70,'D',.83),(72,'W',.92),
        (75,'D',.88),(78,'S',.93),(80,'W',.89),(82,'D',.76),(85,'S',.89),(87,'D',.91),
        (90,'W',.86),(93,'D',.89),(96,'W',.8),(99,'S',.77),(102,'D',.86),(104,'S',.39)])
    score('EN','IntroEnglish',[(.29,3.87,'My name is N-K-J, your business sidekick.'),
                               (4.34,8.81,'N-K-J is an AI agent, but we’re on TEAM HUMAN.')],[
        # My name is
        (7,'S',.78),(10,'D',.89),(13,'W',.74),(17,'W',1),(21,'S',.85),(24,'W',.86),
        # N - K - J
        (28,'S',.51),(31,'D',.78),(33,'S',.58),(36,'W',.97),(39,'D',.76),(42,'S',.84),
        (45,'D',.81),(48,'W',.96),(51,'W',.74),(53,'S',.49),
        # your business sidekick
        (60,'S',.88),(63,'D',.88),(66,'S',.82),(69,'W',.83),(72,'D',.76),(75,'S',.78),
        (78,'D',.99),(81,'W',.74),(84,'S',.67),(87,'W',.86),(90,'S',.91),(92,'W',.56),
        # N - K - J
        (104,'S',.58),(107,'D',.83),(110,'S',.62),(113,'W',.96),(116,'S',.68),
        (119,'D',.93),(122,'W',.97),(125,'W',.74),(127,'S',.45),
        # is an AI agent
        (134,'W',.73),(138,'D',.88),(141,'S',.64),(143,'W',.91),(146,'D',.95),(149,'W',.64),
        (152,'W',.91),(155,'S',.74),(158,'D',.85),(161,'W',.64),(164,'S',.62),
        # but we're on TEAM HUMAN
        (174,'S',.82),(176,'D',.88),(178,'S',.89),(180,'W',.76),(183,'D',.84),(186,'S',.85),
        (190,'W',1),(193,'W',.92),(197,'S',.86),(200,'D',.74),(203,'S',.96),(206,'D',.91),
        (209,'W',.80),(211,'S',.44)])
