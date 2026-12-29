"""Compose model sheets from the Cycles camera renders."""
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw
import numpy as np

root = Path(__file__).resolve().parents[1]
guide = root/'Guide'
background = (248,250,249)
edge = 1024


def place(image, base, x, y, form):
    # The same camera distance is used for all four views. Keep the padding
    # around each still so the figure keeps the same scale across the sheet.
    image = image.convert('RGBA').resize((edge, edge), Image.Resampling.LANCZOS)
    alpha = np.asarray(image.getchannel('A'), dtype=np.float32)/255
    bottom = np.max(np.nonzero(alpha > .5)[0])
    rows, cols = np.ogrid[:edge,:edge]
    if form != 'Basic':
        # Keep the contact shadow beneath the two soles as they turn.
        contact = np.max(alpha*np.exp(np.minimum((rows-bottom)/24,0)),axis=0)
        density = np.zeros_like(alpha)
        for blur, spread, opacity in [(45,20,.13),(13,6,.25)]:
            profile = Image.fromarray(np.uint8(255*contact[None,:]))
            profile = np.asarray(profile.filter(ImageFilter.GaussianBlur(blur)))[0]/255
            density += opacity*profile*np.exp(-((rows-bottom)/spread)**2)
    else:
        density = .17*np.exp(-((cols-.5*edge)/176)**2-((rows-.95*edge)/17)**2)
    shadow = Image.new('RGBA',image.size,(12,64,64))
    shadow.putalpha(Image.fromarray(np.uint8(255*density)))
    shadow.alpha_composite(image)
    base.paste(shadow,(x,y),shadow)


def grid(files, columns, side, gap, path):
    rows = (len(files)+columns-1)//columns
    board = Image.new('RGB',((side+gap)*columns+gap,(side+gap)*rows+gap),background)
    for i,file in enumerate(files):
        im = Image.open(file).convert('RGBA').resize((side,side),Image.Resampling.LANCZOS)
        board.paste(im,(gap+(i%columns)*(side+gap),gap+(i//columns)*(side+gap)),im)
    board.save(path)


for form in ['Basic','Mini','Full']:
    base = root/form
    sheet = Image.new('RGB',(edge*2, edge*2),background)
    if form=='Full':
        files=[base/'Details'/('Wave-'+name+'.png') for name in ('front','angle','side','back')]
        grid(files,4,960,0,guide/'Full-turnaround.png')
        close=[base/'Details'/(name+'.png') for name in ('Thumb-up','Thumb-down','Foot','Toe','Heel','Sole')]
        grid(close,3,790,15,guide/'Feet-and-thumbs.png')
        hands=[base/'Details'/(name+'.png') for name in ('Thumb-up','Thumb-down','Palm')]
        grid(hands,3,900,9,guide/'Hands.png')
    else:
        files=[base/'Views'/(name+'.png') for name in ('Front','ThreeQuarter','Right','Back')]
    for n,file in enumerate(files):
        with Image.open(file) as im:
            place(im,sheet,(n%2)*edge,(n//2)*edge,form)
    sheet.save(base/'Turnaround.png')

reactions = [root/form/'Poses'/(pose+'.png') for form in ('Basic','Mini','Full')
             for pose in ('Sorry','Euphoria','Angry','Frightened')]
grid(reactions,4,570,2,guide/'Expressions.png')

# Use the Front camera parameters to keep the eye line and shell width
# identical. Nothing is stretched or redrawn to make these forms agree.
from typography import outfit
forms=('Basic','Mini','Full')
stage=Image.new('RGB',(2280,1000),background)
label=outfit(46,650)
for form,x,scale,aim,head in (
        ('Basic',349,2.96,1.36,1.16),
        ('Mini',1001,3.54,1.48,1.307),
        ('Full',1792,3.95,1.667,1.73)):
    pixels=235
    side=round(scale*pixels)
    with Image.open(root/form/'Views/Front.png') as source:
        view=source.convert('RGBA').resize((side,side),Image.Resampling.LANCZOS)
    y=round(445-side/2-(aim-head)*pixels)
    base=y+view.getchannel('A').getbbox()[3]
    shadow=Image.new('RGBA',stage.size)
    pen=ImageDraw.Draw(shadow)
    if form=='Basic':
        pen.ellipse((x-163,793,x+163,814),fill=(7,75,71,47))
    else:
        dx,radius=(68,74) if form=='Mini' else (138,101)
        for sign in (-1,1):
            cx=x+sign*dx
            pen.ellipse((cx-radius,base-13,cx+radius,base+6),fill=(7,57,56,108))
    shadow=shadow.filter(ImageFilter.GaussianBlur(11))
    stage.paste(shadow,(0,0),shadow)
    stage.paste(view,(x-side//2,y),view)
    ImageDraw.Draw(stage).text((x,928),form,font=label,fill='#174643',anchor='mm')
stage.save(guide/'Forms.png')

# Rendered costumes and a common label system for the Studio character picker.
family=[
    ('KaoJai','Bold and direct','#007B6E','#E8F8F3'),
    ('KaoOk','Gentle and reassuring','#B64A4C','#FFF0ED'),
    ('KaoPan','Playful and curious','#B15400','#FFF4DF'),
    ('KaoPro','Calm and precise','#203F6A','#EBF1FB')
]
if all((root/'Cast'/name/(form+'.png')).is_file() for name,*_ in family[1:] for form in forms):
    stage=Image.new('RGB',(2150,1590),'#FBFCF9')
    d=ImageDraw.Draw(stage)
    title=outfit(52,700)
    line=outfit(28,450)
    label=outfit(34,650)
    for index,form in enumerate(forms):
        d.text((100,377+index*456),form,font=label,fill='#254443',anchor='mm')
    for col,(name,role,color,tint) in enumerate(family):
        left=202+col*483
        center=left+231
        d.rounded_rectangle((left,28,left+462,1562),radius=44,fill=tint)
        d.text((center,91),"N'"+name,font=title,fill=color,anchor='mm')
        d.text((center,143),role,font=line,fill='#334A4B',anchor='mm')
        for index,form in enumerate(forms):
            path=(root/form if col==0 else root/'Cast'/name)/(form+'.png')
            with Image.open(path) as im:
                cut=im.convert('RGBA')
                cut=cut.crop(cut.getchannel('A').getbbox())
            cut.thumbnail((414,[313,368,417][index]),Image.Resampling.LANCZOS)
            y=377+index*456
            stage.paste(cut,(center-cut.width//2,y-cut.height//2),cut)
    stage.save(guide/'Family.png')
