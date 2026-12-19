# Rebuild the static end card of the Dave & Sophie "Christmas fails" videos (23/12 and 24/12)
# Only the changed parts are repainted: slogan (L336 «All our sites»), photo, name, price, meta line.
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
F='/usr/share/fonts/truetype/google-fonts/'
def font(n,s): return ImageFont.truetype(F+n,s)
GOLD=(247,168,35)
def rowfill(img, y0, y1, x0=0, x1=1080, ref_x=(10,40)):
    a=np.array(img); 
    for y in range(y0,y1):
        c=np.median(a[y,ref_x[0]:ref_x[1]].reshape(-1,3),axis=0).astype(np.uint8)
        a[y,x0:x1]=c
    return Image.fromarray(a)
def slogan(img):
    a=np.array(img)
    band=a[285:327,318:1005].reshape(-1,3)
    # background of the banner: darkest 40% of the band
    lum=band.mean(1); bg=np.median(band[lum<np.percentile(lum,40)],axis=0).astype(np.uint8)
    a[283:329,315:1008]=bg; img=Image.fromarray(a); d=ImageDraw.Draw(img)
    f=font('Poppins-Bold.ttf',30); txt='ONE HUB. ALL OUR SITES.'
    # letter-spaced, centred on the old line
    sp=3; w=sum(d.textlength(ch,font=f)+sp for ch in txt)-sp; cx=660; x=cx-w/2; y=305
    for ch in txt:
        d.text((x,y),ch,font=f,fill=GOLD,anchor='lm'); x+=d.textlength(ch,font=f)+sp
    L=w/2+22
    d.line([(cx-L-38,y),(cx-L,y)],fill=GOLD,width=4); d.line([(cx+L,y),(cx+L+38,y)],fill=GOLD,width=4)
    return img
def photo(img, path):
    p=Image.open(path).convert('RGB')
    bg=Image.new('RGB',p.size,(255,255,255)); diff=ImageChops.difference(p,bg).convert('L').point(lambda v:255 if v>18 else 0)
    bb=diff.getbbox(); 
    if bb: p=p.crop((max(0,bb[0]-30),max(0,bb[1]-30),min(p.width,bb[2]+30),min(p.height,bb[3]+30)))
    p.thumbnail((640,640),Image.LANCZOS)
    d=ImageDraw.Draw(img); d.rectangle([140,450,940,1110],fill=(255,255,255))
    img.paste(p,(540-p.width//2,780-p.height//2)); return img
def texts(img, name, price, meta, do_name=True):
    if do_name: img=rowfill(img,1150,1290)
    img=rowfill(img,1295,1465)
    d=ImageDraw.Draw(img)
    if do_name:
        f=font('Poppins-Medium.ttf',44); words=name.split(); lines=[]; cur=''
        for w in words:
            t=(cur+' '+w).strip()
            if d.textlength(t,font=f)>840 and cur: lines.append(cur); cur=w
            else: cur=t
        lines.append(cur)
        y0=1190 if len(lines)>1 else 1220
        for i,l in enumerate(lines[:2]): d.text((540,y0+i*58),l,font=f,fill=(255,255,255),anchor='mm')
    d.text((540,1352),price,font=font('Poppins-Bold.ttf',112),fill=GOLD,anchor='mm')
    d.text((540,1434),meta,font=font('Poppins-Regular.ttf',33),fill=(225,232,245),anchor='mm')
    return img
if __name__=='__main__':
    src,out,mode=sys.argv[1:4]
    img=Image.open(src).convert('RGB'); img=slogan(img)
    if mode=='baubles':
        img=photo(img,'/home/claude/wk52/vids/bauble_src.jpg')
        img=texts(img,'Bloomingville Jayli wooden baubles, set of 3','£11.34','Home Gear World · price checked 17 Dec 2026, may change')
    elif mode=='dinnerset':
        img=texts(img,'','£59.99','Home Gear World · price checked 17 Dec 2026, may change',do_name=False)
    img.save(out); print('ok',out)
