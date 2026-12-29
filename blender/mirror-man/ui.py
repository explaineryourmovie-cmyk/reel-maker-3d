from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/usr/share/fonts/opentype/inter/Inter-%s.otf'; ft=lambda w,s: ImageFont.truetype(F%w,s)
W,H=1080,2340; f=Image.open('face.png').convert('RGB').resize((W,H),Image.LANCZOS)
sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(sh)
for y in range(H): 
    a=max(0,1-y/330)*110+max(0,(y-1620)/720)*190; d.line((0,y,W,y),fill=int(min(200,a)))
f.paste((8,10,10),(0,0),sh); d=ImageDraw.Draw(f,'RGBA'); Y=(255,214,40)
d.ellipse((W/2-26,48,W/2+26,100),fill=(0,0,0))
d.text((92,52),'7:42',font=ft('SemiBold',46),fill='white')
d.rounded_rectangle((905,58,975,94),9,outline=(255,255,255,230),width=4); d.rounded_rectangle((912,65,952,87),4,fill='white'); d.rounded_rectangle((978,69,984,83),3,fill='white')
for i in range(4): d.rounded_rectangle((820+i*17,92-10-i*8,831+i*17,94),3,fill='white')
t='Face Zoom'; w=d.textlength(t,font=ft('Bold',58)); x0=W/2-(w+190)/2
d.rounded_rectangle((x0-10,176,x0+w+206,290),57,fill=(10,14,13,165)); d.text((x0+36,197),t,font=ft('Bold',58),fill='white')
d.rounded_rectangle((x0+w+66,203,x0+w+172,263),30,fill=Y); d.ellipse((x0+w+116,207,x0+w+168,259),fill='white')
# face corner brackets
for cx,sx in((120,1),(960,-1)):
    for cy,sy in((560,1),(1740,-1)):
        d.line((cx,cy,cx+sx*90,cy),fill=(255,255,255,235),width=9); d.line((cx,cy-sy*4,cx,cy+sy*90),fill=(255,255,255,235),width=9)
# zoom row
for i,(z,on) in enumerate((('1x',0),('2x',0),('3x',1),('5x',0))):
    cx=W/2+(i-1.5)*170; r=62 if on else 50; d.ellipse((cx-r,1890-r,cx+r,1890+r),fill=(10,14,13,190)); 
    fo=ft('Bold',46 if on else 38); d.text((cx,1890),z,font=fo,fill=Y if on else 'white',anchor='mm')
cx,cy=W/2,2120; d.ellipse((cx-104,cy-104,cx+104,cy+104),outline='white',width=11); d.ellipse((cx-82,cy-82,cx+82,cy+82),fill='white')
d.rounded_rectangle((150,2060,270,2180),28,outline=(255,255,255,220),width=6); d.ellipse((187,2097,233,2143),fill=(255,255,255,220))
d.arc((815,2065,925,2175),30,330,fill='white',width=9); d.polygon([(925,2060),(930,2112),(885,2095)],fill='white')
f.save('ui.png')
