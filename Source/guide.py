from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageDraw, ImageFont
import sys,json,wave
import numpy as np
from typography import TITLE, title_face
here=Path(sys.argv[1])
root=Path(__file__).resolve().parents[1]
for size,name in [(550,'Body'),(720,'Bold'),(800,'Heavy')]:
    fm.registerFont(TTFont(name,str(here/(str(size)+'.ttf'))))
fm.registerFont(TTFont('Outfit',title_face()))
fm.registerFont(TTFont('Code','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'))
W,H=960,660
c=canvas.Canvas(str(root/'Guide'/'Character-guide.pdf'),pagesize=(W,H),pageCompression=1,initialFontName='Body')
c.setTitle(TITLE+'   /   Character guide   •   Basic, Mini and Full')
c.setAuthor('KaoJai.ai')
ink='#103739';dark='#0B3438';teal='#087C73';pale='#E3F8F3';mint='#B8F7E4';grey='#476465';line='#CCDCD9';paper='#FBFCF9';white='#FFFFFF'
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def rule(x,y,x1,y1,col=line,width=.8):
    c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.line(x,H-y,x1,H-y1)
def dot(x,y,r,color):
    c.setFillColor(HexColor(color));c.circle(x,H-y,r,fill=1,stroke=0)
def text(x,y,t,size=14,font='Body',color=ink,align='L'):
    c.setFillColor(HexColor(color));c.setFont(font,size)
    f={'L':c.drawString,'C':c.drawCentredString,'R':c.drawRightString}[align]
    f(x,H-y,t)
    return fm.stringWidth(t,font,size)
def para(x,y,t,w,size=14,leading=21,color=grey,font='Body'):
    row=''
    for word in t.split():
        test=(row+' '+word).strip()
        if fm.stringWidth(test,font,size)>w:
            text(x,y,row,size,font,color);y+=leading;row=word
        else:row=test
    if row:text(x,y,row,size,font,color)
    return y
def small(x,y,t,color=teal,align='L'):
    text(x,y,t,11,'Code',color,align)
def photo(rel,x,y,w,h=None,trim=True,quality=2,ground=None):
    if h is None:h=w
    im=Image.open(root/rel).convert('RGBA')
    if trim:im=im.crop(im.getbbox())
    scale=min(w/im.width,h/im.height);tw=im.width*scale;th=im.height*scale
    im.thumbnail((int(w*quality),int(h*quality)),Image.Resampling.LANCZOS)
    bottom=y+(h+th)/2 if ground is None else ground
    c.drawImage(ImageReader(im),x+(w-tw)/2,H-bottom,tw,th,mask='auto')
def shadows(cx,cy,w,h):
    for i in range(15):
        c.saveState();c.setFillColor(HexColor('#00403D'));c.setFillAlpha(.007+i*.00085);c.ellipse(cx-w*(1-.04*i),H-cy-h*(1-.05*i),cx+w*(1-.04*i),H-cy+h*(1-.05*i),fill=1,stroke=0);c.restoreState()
def mark(x,y,col):
    c.setStrokeColor(HexColor(col));c.setLineWidth(1.8)
    p=c.beginPath();p.moveTo(x+4,H-y);p.lineTo(x+16,H-y);p.curveTo(x+20,H-y,x+20,H-y-3,x+20,H-y-5);p.lineTo(x+20,H-y-11);p.curveTo(x+20,H-y-15,x+18,H-y-16,x+16,H-y-16);p.lineTo(x+8,H-y-16);p.lineTo(x+4,H-y-19);p.lineTo(x+4,H-y-16);p.curveTo(x,H-y-16,x,H-y-13,x,H-y-11);p.lineTo(x,H-y-5);p.curveTo(x,H-y-2,x,H-y,x+4,H-y);p.close();c.drawPath(p,stroke=1)
    for dx in (6,14):dot(x+dx,y+6,1.24,col)
    c.bezier(x+7,H-y-9,x+8,H-y-12,x+12,H-y-12,x+13,H-y-9)
    rule(x+10,y-1,x+10,y-3,col,1.7);dot(x+10,y-4,1.65,col)
def page(n,section,title,desc=''):
    c.showPage();box(0,0,W,H,paper)
    c.bookmarkPage(str(n));c.addOutlineEntry(title,str(n))
    mark(44,31,teal)
    width=text(78,44,TITLE,12,'Outfit',teal)
    small(78+width,44,'   /   '+section.upper())
    small(915,44,'1.0    /    '+str(n).rjust(2,'0'),grey,'R')
    rule(44,64,916,64)
    text(44,118,title,37,'Outfit')
    if desc:para(45,149,desc,870,14,20)
def foot(t):
    rule(44,602,916,602);small(44,630,t,grey);text(916,630,'KaoJai.ai',12,'Heavy',teal,'R')
def item(x,y,title,t,w=350):
    text(x,y,title,18,'Heavy');return para(x,y+24,t,w,13.7,20)
def label(x,y,t):text(x,y,t,13,'Bold',grey,'C')
box(0,0,W,H,pale)
c.bookmarkPage('1');c.addOutlineEntry(TITLE,'1')
mark(47,42,teal);small(82,56,'KAOJAI.AI     /     CHARACTER GUIDE')
small(908,56,'BASIC   /   MINI   /   FULL      1.0',teal,'R')
text(44,155,TITLE,67,'Outfit',teal)
text(47,197,'A calm smile in motion',22,'Bold',ink)
shadows(140,554,78,7)
for x in (352,400):shadows(x,553,40,6)
for x in (650,785):shadows(x,553,66,9)
photo('Basic/Basic.png',54,300,174,230,quality=3,ground=518)
photo('Mini/Mini.png',255,256,228,306,quality=3,ground=552)
photo('Full/Full.png',516,133,389,431,quality=2.8,ground=552)
rule(46,604,913,604,'#9BCEC4');small(47,632,'DESIGN     /     PERFORMANCE     /     PRODUCTION',teal)
page(2,'Character','The body does the talking')
photo('Full/Poses/Jump.png',56,165,425,375)
item(536,184,'A sturdy silhouette','The chat bubble is the entire body. The soft corners, broad feet and short reach keep the character grounded, even in midair.',366)
item(536,310,'Joy through timing','Compress for a moment, lift quickly and settle softly. The stem stays upright through the bounce. The ball stays round and moves with the face.',360)
item(536,435,'Direct and determined','Start a gesture with one clear shift of weight. Hold the end pose long enough to read. Use the round eyes and shallow smile by default.',360)
foot('REFERENCE   /   Broad feet, a single front point and a steady antenna keep the silhouette recognizable.')
page(3,'Construction','How the three profiles differ','Basic is slim and floats. Mini shares Full’s shell, curved face panel and antenna. Only the limbs change.')
for i,(form,w,h,depth) in enumerate([('Basic',113,224,43),('Mini',149,277,59),('Full',173,312,59)]):
    cx=100+i*144
    photo(form+'/Views/Right.png',cx-w/2,497-h,w,h)
    span=depth*1.70
    rule(cx-span/2,513,cx+span/2,513,teal,1)
    for sign in (-1,1):rule(cx+span/2*sign,508,cx+span/2*sign,518,teal)
    small(cx,540,form.upper()+'  /  '+str(depth),teal,'C')
for j,(k,v) in enumerate([('Shell width', '100'),('Shell height', '85'),('Depth with face','44  /  61  /  61'),('Panel width', '79'),('Eye diameter and spacing','16    /    37 between centers'),('Smile stroke','4.8 thick'),('Ball diameter','25  /  31  /  31')]):
    y=203+j*39
    text(488,y,k,13.6,'Bold');text(914,y,v,13.6,'Body',grey,'R');rule(488,y+13,914,y+13)
para(488,499,'Read each group in Basic, Mini, Full order. Round the shell width to 100. Height excludes the antenna and speech tail. The diagrams mark shell depth without the face.',418,13.5,19)
foot('PROFILE   /   Use the dimension report in each Print folder for the finished figure in millimeters.')
for n,form,description in [
        (4,'Basic','Basic floats without limbs. The front point peeks below the rounded back.'),
        (5,'Mini','Keep Full’s face at the same proportions. The short arms end in round hands above two close-set feet.'),
        (6,'Full','Use this neutral stance for modeling. Wave opens with the right mitten raised and both feet planted.')]:
    page(n,'Turnaround',form+' form',description)
    for i,(file,t) in enumerate([('Front','Front'),('ThreeQuarter','Three-quarter'),('Left','Character left'),('Right','Character right'),('Back','Back'),('RearQuarter','Rear three-quarter'),('Top','Top'),('Bottom','Bottom')]):
        x=43+221*(i%4);y=173+211*(i//4)
        photo(form+'/Views/'+file+'.png',x,y,205,164,False)
        label(x+102,y+183,t)
    foot('FILES   /   '+form+'/Views   •   Transparent PNGs     /     '+form+'/Model-sheet.svg   •   Editable outlines')
page(7,'Full form','How the limbs fit','The shell meets each limb along a flush seam. The outer arm curves smoothly into the mitten, with one small thumb.')
for j,(file,title,desc) in enumerate([
        ('Shoulder','Shoulder','The shoulder turns inside the shell. A fine contact line keeps the two pieces distinct.'),
        ('Front','Front point','A continuous teal border wraps the white speech tail. Keep this single point clear of the leg.'),
        ('Profile','Side profile','The right leg sits behind the front point. Its upper edge fits the curve of the shell.'),
        ('Back','Rounded back','A smooth rounded rectangle closes the back. The speech point stays on the front only.')]):
    x=44+447*(j%2)
    y=188+203*(j//2)
    box(x,y,174,174,pale)
    photo(('Full/Views/' if file=='Back' else 'Full/Details/')+file+'.png',x,y,174,174,False,3)
    text(x+194,y+34,title,17,'Heavy')
    para(x+194,y+59,desc,218,13,19)
foot('FULL   /   The shoulder and leg sockets stay with the shell. The limbs move independently.')
page(8,'Full form','The shape of the hands and feet','The thumb makes the only notch in each mitten. Keep the upper leg nearly cylindrical with a slight outward lean.')
for j,(file,title,desc) in enumerate([
        ('Thumb-up','Raised hand','The thumb rises from the inner edge of the round palm.'),
        ('Thumb-down','Relaxed hand','The outer curve runs from shoulder to fingertip.'),
        ('Palm','Palm up','Turn the whole hand. Keep the thumb on the inner curve.'),
        ('Toe','Toe','The toe curves up and forward from a broad base.'),
        ('Heel','Instep','A shallow dip joins the toe to the straight leg.'),
        ('Sole','Sole','One flat base blends into the sides. Leave the underside plain.')]):
    x=44+297*(j%3)
    y=187+206*(j//3)
    box(x,y,162,162,'#EBF6F3')
    photo('Full/Details/'+file+'.png',x,y,162,162,False,3)
    text(x+173,y+39,title,13.6,'Heavy')
    para(x+173,y+61,desc,107,12.1,17)
foot('SCULPT   /   The toe spans about 1.3 times the width of the leg. Keep both soles planted in Wave and Hello.')
page(9,'Appearance','A soft surface with a clear outline','Keep the edges easy to read when the character is small. Reserve individual fibers for close shots.')
photo('Full/Full.png',45,186,379,380)
small(490,192,'FLAT COLORS   /   sRGB')
box(490,206,196,57,'#11BAA6');box(686,206,222,57,'#FFFFFF')
text(505,240,'Teal   #11BAA6',15,'Heavy',dark);text(705,240,'White   #FFFFFF',15,'Heavy',ink)
item(490,306,'Close-up and film','Blender uses cool teal fibers and a warm ivory face. The rendered color varies with the light. Switch the Plush modifier off for smoother surfaces.',410)
item(490,438,'Web and collectible','Use the matte GLB for interaction. In Studio, compare Plush, Vinyl and Flat. In a paint proof, match the physical teal under neutral light before deciding on the final finish.',410)
foot('FACE   /   Keep the eyes solid teal and the smile a single stroke. Only Sorry adds a tear.')
page(10,'Rigging','Pose from the center out','At 24 frames per second, Basic uses six bones, Mini uses 18 and Full uses 20. The propeller adds one on N’KaoPan.')
left=[('Root','Move the whole character, including both feet. Use this for travel or lift.'),('Shell','Tilt the body. Use small amounts of vertical squash with a little sideways expansion.'),('Antenna  /  Tip','Keep the post aligned with the face. Only Think and Look Around add a small tilt, up to 0.65°.'),('Eyes  /  Smile','Use the custom properties on these pose bones to drive 19 shape keys. Eyes also controls the tear.')]
right=[('Arm  /  Elbow','Start the gesture at the shell. Bend the arm in a broad curve and check the silhouette from the side.'),('Hand  /  Thumb','Move Mini’s round hand as a whole. On Full, the thumb is part of the mitten surface. Flex it only slightly.'),('Thigh  /  Shin  /  Foot','Start with straight legs. Follow the shell with the thighs and adjust each foot to hold its ground contact.'),('Left and right','L and R follow the character. Full waves with its right hand on the viewer’s left.')]
for i,items in enumerate([left,right]):
    x=45+452*i;small(x,196,'ALL FORMS' if not i else 'MINI AND FULL')
    for j,(name,desc) in enumerate(items):
        y=232+j*91
        text(x,y,name,16,'Heavy');para(x,y+21,desc,390,13,18)
foot('BLENDER   /   Open the armature in Pose Mode. Toggle overlays with Shift + Alt + Z to see controls.')
page(11,'Movement','A vocabulary of gestures','Use one readable gesture at a time. All of these examples keep the same default face.')
for i,(form,name,t) in enumerate([('Basic','LookAround','Curious'),('Mini','Dance','Playful'),('Full','Think','Considering'),('Full','Wai','Respectful'),('Full','Wave','Welcoming'),('Full','Point','Direct'),('Mini','Run','Determined'),('Full','Jump','Delighted')]):
    x=40+222*(i%4);y=177+204*(i//4)
    photo(form+'/Poses/'+name+'.png',x+9,y,185,140)
    text(x+101,y+161,t,14,'Heavy',ink,'C')
    small(x+101,y+179,form+' / '+name,grey,'C')
foot('DEFAULT   /   Start with all face controls at zero. Let the stance and timing carry the feeling.')
page(12,'Expressions','Four rare reactions','Reserve these faces for strong emotions. In Studio, choose Motion / Emotion to see the whole gesture on any form.')
reactions=[
    ('Sorry','The eyes slope down. A single tear appears on the viewer’s right.'),
    ('Euphoria','The eyes curve into arcs as the smile spreads and the body lifts.'),
    ('Angry','The eyes tilt inward and the smile tightens into a firm line.'),
    ('Frightened','The eyes stretch into ovals. The mouth draws into a short curve.')]
for j,(name,desc) in enumerate(reactions):
    x=43+222*j
    for row,form in enumerate(('Basic','Mini','Full')):
        photo(form+'/Poses/'+name+'.png',x,171+98*row,206,91,quality=3)
    text(x+103,491,name,16,'Outfit',ink,'C')
    para(x+12,515,desc,181,12.5,17)
foot('STUDIO   /   Use Face to hold a reaction. Select Calm to return to the round eyes and smile.')

# Draw the Thai in one shaping pass per line. Voice timing and full text come
# from the same cue sheets as the interactive viewer and the Blender actions.
thai_path='/usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf'
fm.registerFont(TTFont('Thai',thai_path))
thai=ImageFont.truetype(thai_path,size=84,layout_engine=ImageFont.Layout.RAQM)
def thai_line(x,y,line):
    left,top,right,bottom=thai.getbbox(line,anchor='ls')
    image=Image.new('RGBA',(right-left+4,bottom-top+4))
    ImageDraw.Draw(image).text((2-left,2-top),line,font=thai,fill=ink,anchor='ls')
    # Provide searchable text beneath the shaped glyphs.
    c.saveState();c.setFont('Thai',14);c.drawString(x,H-y,line,mode=3);c.restoreState()
    c.drawImage(ImageReader(image),x+(left-2)/6,H-y-(bottom+2)/6,
                image.width/6,image.height/6,mask='auto')
def seconds(frames):
    hundredths=(frames*100+12)//24
    return f'{hundredths/100:.2f}'
def waveform(path,x,y,w):
    with wave.open(str(path),'rb') as clip:
        samples=np.frombuffer(clip.readframes(clip.getnframes()),'<i2').astype(float)
        samples=samples.reshape(-1,clip.getnchannels()).mean(1)
    envelope=np.array([np.max(np.abs(part)) for part in np.array_split(samples,84)])
    for i,height in enumerate(envelope/envelope.max()):
        col=x+(i+.5)*w/len(envelope)
        rule(col,y-max(.6,height*20),col,y+max(.6,height*20),teal,1.15)
page(13,'Dialogue','Three Thai takes and an English introduction','Choose Motion / Talk in Studio. The Thai takes trim quiet starts and ends while keeping the pauses between phrases.')
for x,t in [(44,'STUDIO  /  ACTION'),(218,'SPOKEN LINE'),(554,'RECORDING'),(759,'VOICE FILE  /  TIMING')]:
    small(x,194,t)
rule(44,207,916,207)
for j,(code,name) in enumerate([('TH','Thai hello'),('TH2','Thai tagline'),('TH3','Thai help'),('EN','English intro')]):
    path=root/'Voice'/('Intro-'+code+'.wav')
    take=json.loads(path.with_suffix('.json').read_text())
    center=249+83*j
    text(44,center-3,name,15,'Outfit')
    small(44,center+17,take['action'],grey)
    sentences=[cue['text'] for cue in take['sentences']]
    for i,sentence in enumerate(sentences):
        y=center+5+20*(i-(len(sentences)-1)*.5)
        if code=='EN':text(218,y,sentence,12.5)
        else:thai_line(218,y,sentence)
    waveform(path,554,center,165)
    text(759,center-3,path.name,13.5,'Bold')
    small(759,center+17,'%d f   /   %s s'%(take['frames'],seconds(take['frames'])),grey)
    rule(44,center+41,916,center+41)
para(44,568,'Start the matching WAV at frame 1 in Blender. All three forms use the same speech timing at 24 frames per second.',865,13.5)
foot('VOICE   /   Each take includes WAV and MP3 audio, SRT captions and a JSON sheet of mouth cues.')

page(14,'Dialogue','Speak with one stroke','Keep the eyes round. Vary the smile on strong syllables. Only N’KaoPan speaks with an open mouth.')
photo('Guide/Studio-Thai.png',44,180,478,289,False,2.5)
item(552,204,'Use a recorded take','Play Thai hello, Thai tagline, Thai help or English intro. Each action includes its own mouth movement. Studio plays the paired audio.',352)
item(552,322,'Try a new line','Open Motion / Talk. Choose Speak, or Explain on Mini and Full. Use Add voice at the bottom. Studio follows the rhythm of your recording.',353)
rule(44,490,916,490)
# Project the centerlines used in model.py at a shared scale.
for j,(key,width,depth) in enumerate([('Rest',.195,.109),('SpeakWide',.240,.070),
                                      ('SpeakSmall',.107,.036),('SpeakDeep',.155,.151)]):
    x=149+j*221
    stroke=c.beginPath()
    for k in range(33):
        t=k/16-1
        y=535+150*depth*(.5-.78*t*t-.22*t**4)
        (stroke.moveTo if k==0 else stroke.lineTo)(x+150*width*t,H-y)
    c.saveState();c.setStrokeColor(HexColor('#11BAA6'));c.setLineWidth(14.4)
    c.setLineCap(1);c.setLineJoin(1);c.drawPath(stroke,stroke=1,fill=0);c.restoreState()
    label(x,580,key)
foot('BLENDER   /   Key the Smile bone’s custom properties. Return all three to zero for the resting smile.')

basic=json.loads((root/'Basic'/'actions.json').read_text())['loopFrames']
full=json.loads((root/'Full'/'actions.json').read_text())['loopFrames']
extras=[(name,n) for name,n in full.items() if name not in basic]
page(15,'Animation','Choose an action',
     f'All forms share {len(basic)} actions. Mini adds nine. Full also performs the wai. Timing is shown at 24 frames per second.')
common=list(basic.items())
for idx,(header,clips) in enumerate([('ALL FORMS',common[:10]),('ALL FORMS',common[10:]),('MINI AND FULL',extras)]):
    x=44+301*idx
    small(x,196,header);small(x+200,196,'FRAMES',teal,'R');small(x+270,196,'SEC',teal,'R')
    rule(x,208,x+270,208)
    for j,(name,n) in enumerate(clips):
        y=232+31*j
        text(x,y,'Wai   (Full only)' if name=='Wai' else name,13.8,'Bold');text(x+200,y,str(n),13,'Code',grey,'R')
        text(x+270,y,seconds(n).rstrip('0').rstrip('.'),13,'Code',grey,'R')
        rule(x,y+10,x+270,y+10)
para(44,553,'In Blender, start at frame 1 and stop at the frame count shown here. The next key repeats the first pose. Walk and Run stay in place so you can control travel with Root.',855,13.5,19)
foot('TIMING   /   The actions.json file in each form folder lists every clip, control and shape key.')
page(16,'Workflow','Make a shot in NKJ Studio')
studio_url='https://kaojai-ai.github.io/nkj-studio/'
width=text(913,115,studio_url.removeprefix('https://'),14,'Bold',teal,'R')
rule(913-width,119,913,119,teal)
c.linkURL(studio_url,(913-width,H-122,913,H-99),relative=0,thickness=0)
photo('Guide/Studio-Cast.png',45,167,520,342)
item(598,166,'1   Click the colored name','Choose a character. Use the lower-left switch to transform between Basic, Mini and Full. Open Motion and pick an action.',305)
item(598,298,'2   Frame it','Drag to orbit and scroll to zoom. Use Look for lighting, material and background.',305)
item(598,408,'3   Export','Choose PNG for a still or GLB for a 3D file. For a speaking take, Video includes the voice. Frames pairs the PNG sequence with a separate WAV.',305)
para(45,560,'When exporting a GLB, Freeze current pose saves a static model. Leave it off to keep the rig, actions and facial controls.',867,13.5)
foot('REQUIREMENTS   /   WebGL 2 in a current desktop browser. Video options depend on codec support.')
page(17,'Characters','Match the character to the scene','Open the character menu by clicking the name. A character keeps your current form and any compatible action you chose.')
cast=[
 ("N'KaoJai",'Full/Full.png',teal,'Bold and direct','Use a confident wave to open a launch. Both Mini and Full keep their feet planted.'),
 ("N'KaoOk",'Cast/KaoOk/Full.png','#B64A4C','Gentle and reassuring','A nod, a small bow or a wai welcomes guests. The daisy sits high on the rose-gold shell.'),
 ("N'KaoPan",'Cast/KaoPan/Full.png','#B15400','Playful and curious','Mini celebrates and Full dances. Only this character has an open smile. The hub lights as the propeller spins.'),
 ("N'KaoPro",'Cast/KaoPro/Full.png','#203F6A','Calm and precise','Mini points out a detail. Full presents the result. Keep the black glasses and teal tie visible.')]
for i,(who,asset,shade,nature,line1) in enumerate(cast):
    x=44+(i%2)*448;y=186+(i//2)*195
    photo(asset,x,y+5,146,158,quality=3.5)
    text(x+157,y+31,who,23,'Outfit',shade)
    text(x+157,y+58,nature,14,'Heavy')
    para(x+157,y+82,line1,246,13,18)
rule(44,361,915,361)
foot('SPEECH   /   The four demos use N’KaoJai’s voice. Use Add voice under Talk to give another character a new line.')
page(18,'Signals','Light the antenna','Only the tip or propeller hub lights. At the default 2× speed, each Studio loop lasts two seconds.')
photo('Guide/Signal.png',44,179,441,266,False)
modes=[('Off','Original color','off'),('On','Constant yellow','on'),('Detected','Two even taps','..'),
       ('Thinking','A slow breath','-'),('Processing','Alternating beats','.-.-'),('Complete','A held finish','..-'),
       ('Attention','A long first beat','-..'),('Rainbow','A cycle of colors','rgb')]
for j,(name,desc,pattern) in enumerate(modes):
    y=191+j*35
    text(511,y,name,13.8,'Heavy')
    text(622,y,desc,12.6,'Body',grey)
    x=780
    gold='#D7920C'
    if pattern in ('off','on'):
        dot(x+5,y-4,5,teal if pattern=='off' else gold)
    elif pattern=='rgb':
        for i,color in enumerate(('#F4535A','#E79414','#E7C73A','#3BAE5F','#12B1AF','#4C87EB','#8B63DB','#D464AC')):
            dot(x+5+i*16,y-4,5,color)
    else:
        for beat in pattern:
            if beat=='.':
                dot(x+4,y-4,4,gold)
                x+=48 if name=='Detected' else 16
            else:
                c.setFillColor(HexColor(gold));c.roundRect(x,H-y,27,8,4,fill=1,stroke=0)
                x+=35
    if j!=7:rule(511,y+12,913,y+12)
rule(44,472,913,472)
item(44,505,'Mix a rhythm','Choose Pulse for soft fades or On / off for clean cuts. Tap a dot or dash to change its length. Mix up to five beats. Reset restores the preset.',404)
item(510,505,'Hold a pose','Enable Loop light only for one silent cycle on a still pose. Set the speed from 0.5× to 2×. Rainbow also changes the halo and reflection.',405)
foot('BLENDER AND USD   /   The seven original light states appear in the native files. See Guide/Signals.mp4.')
page(19,'Production','Choose the right source file')
entries=[('BLEND','Edit and render','Open the form in Blender 4.3.2 or a compatible version. Choose an action in the Action Editor and use F12 for a transparent studio render.'),('GLB','Web and apps','Load the skin and clips, then scale the scene as a whole. For a glowing tip, use the Three.js controller in Studio/source/antenna.js.'),('FBX','Animation transfer','Import the rig and animation takes. Check unit scale, shading and facial playback in the receiving application.'),('USDC','USD scenes','Select action and signal variants on /NKaoJai. Set the timeline to the chosen clip length. Rest gives the neutral bind pose.'),('USDZ','AR preview','Preview Basic dancing or Mini and Full waving at 30 cm. Test placement and playback in your target viewer.'),('PNG MP4 WebM','Movie references','Pair front and three-quarter PNGs with an MP4 of the same form for movie generation. Use transparent WebM clips to layer a speaking character over footage.')]
for j,(ext,use,desc) in enumerate(entries):
    y=167+71*j
    text(45,y,ext,15,'Code',teal);text(177,y,use,15,'Heavy')
    para(395,y,desc,515,13.3,18)
    if j!=5:rule(45,y+49,914,y+49)
foot('COORDINATES   /   Blender uses +Z up and faces −Y. Web and USD use +Y up and face +Z.')
page(20,'Collectibles','Print a 100 mm proof','The single-piece files each contain one closed solid. The smooth print surface leaves room for paint or a matte coating.')
photo('Guide/Print.png',38,168,884,208)
for j,(form,desc) in enumerate([
    ('Basic','The 52 mm white display base keeps the front point clear. The base counts toward the height.'),
    ('Mini','Two close-set feet meet the bed directly. Use the neutral pose to check the compact stance.'),
    ('Full','The Wave print fuses limbs to the shell. Use the separate socket kit to test the joints.')]):
    data=json.loads((root/form/'Print'/(form+'-100mm.json')).read_text())
    x=45+j*297
    text(x,403,form,18,'Heavy')
    small(x,431,' × '.join('%g'%round(v,1) for v in data['dimensions_xyz_mm'])+' mm   /   W × D × H')
    para(x,460,desc,262,13.1,18)
para(45,555,'Use 3MF for color assignments or STL for a single material. Check the colors in your slicer. Test balance and antenna strength on a printed sample before manufacturing.',865,14,19)
foot('STATUS   /   Digital prototypes for display. Physical durability and child safety have not been tested.')
c.showPage()
c.bookmarkPage('21');c.addOutlineEntry('Full form • Assembly and joint fit','21')
box(0,0,W,H,paper)
photo('Full/Print/Socket-kit/Assembly.png',0,0,W,H,False,3)
c.save()
