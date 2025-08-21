from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

img_dir = Path('static/img')
img_dir.mkdir(parents=True, exist_ok=True)

# --- Logo ---
logo = Image.new('RGBA', (256,256), (0,0,0,0))
d = ImageDraw.Draw(logo)
d.ellipse([16,16,240,240], fill=(19,195,110,255))
d.rectangle([98,60,158,180], fill=(255,255,255,255))
d.polygon([(128,40),(168,80),(88,80)], fill=(255,255,255,255))
# Try to write "TNP"
try:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 64)
except:
    font = ImageFont.load_default()
d.text((78,190), "TNP", fill=(255,255,255,255), font=font)
logo.save(img_dir/"logo.png")

# --- Hero ---
hero = Image.new('RGB', (1200,800), (250,255,250))
d = ImageDraw.Draw(hero)
# gradient stripes
for i in range(0,800,8):
    g = 200 + (i//8)%30
    d.rectangle([0,i,1200,i+8], fill=(g,255,230))
# sun
d.ellipse([850,60,1130,340], fill=(255,209,102))
# buildings (simple blocks)
colors = [(25,212,166),(19,195,110),(80,220,160),(140,230,190)]
x=80
for w,h,c in [(160,260,colors[0]),(120,340,colors[1]),(200,300,colors[2]),(140,380,colors[3])]:
    d.rectangle([x,800-h,x+w,800], fill=c)
    x+= w+40
# caption
try:
    big = ImageFont.truetype("DejaVuSans-Bold.ttf", 72)
    small = ImageFont.truetype("DejaVuSans.ttf", 36)
except:
    big = ImageFont.load_default()
    small = ImageFont.load_default()
d.text((60,60), "TAKA NI PESA", fill=(9,36,26), font=big)
d.text((60,140), "Clean streets, happy hearts!", fill=(9,36,26), font=small)
hero.save(img_dir/"hero.png")

print("Generated static/img/logo.png and static/img/hero.png ✔")
