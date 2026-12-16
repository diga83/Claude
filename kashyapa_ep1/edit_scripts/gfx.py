from PIL import Image, ImageDraw, ImageFont, ImageFilter
R="/tmp/claude-0/s/469972092056/scratchpad"
def font(f,size,w=None):
    ft=ImageFont.truetype(f"{R}/fonts/{f}",size)
    if w:
        try: ft.set_variation_by_axes([w])
        except Exception as e: print(e)
    return ft
def spaced(d,text,ft,cx,y,sp,fill):
    ws=[d.textlength(ch,font=ft) for ch in text]; W=sum(ws)+sp*(len(text)-1); x=cx-W/2
    for ch,w in zip(text,ws): d.text((x,y),ch,font=ft,fill=fill); x+=w+sp
    return W
def card(name,big,small,y,bigsize,bg=None,band=True):
    W,H=1920,1080
    base=Image.new("RGBA",(W,H),bg or (0,0,0,0))
    if band and not bg:  # soft dark vignette band behind text for legibility
        g=Image.new("L",(1,H),0)
        for yy in range(H):
            dd=abs(yy-(y+bigsize*0.75))/(bigsize*2.2); g.putpixel((0,yy),int(150*max(0,1-dd)**2))
        base.putalpha(g.resize((W,H)))
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
    fb=font("Cinzel.ttf",bigsize,600); fs=font("Cormorant.ttf",int(bigsize*0.30),500)
    spaced(ds,big,fb,W/2+3,y+4,bigsize*0.22,(0,0,0,220)); sh=sh.filter(ImageFilter.GaussianBlur(7))
    base=Image.alpha_composite(base,sh); d=ImageDraw.Draw(base)
    w=spaced(d,big,fb,W/2,y,bigsize*0.22,(244,232,205,255))
    ry=y+bigsize*1.38
    d.line([(W/2-w*0.33,ry),(W/2+w*0.33,ry)],fill=(201,162,90,255),width=2)
    spaced(d,small,fs,W/2,ry+bigsize*0.17,bigsize*0.10,(226,205,160,255))
    base.save(f"{R}/gfx/{name}")
card("title.png","KASHYAPA","EPISODE ONE",600,150)
card("end.png","KASHYAPA","END OF EPISODE ONE",420,96,bg=(0,0,0,255))
