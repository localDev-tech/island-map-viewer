"""Create original sample art and matching semantic polygons."""
import json
import random
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
land = [(60,210),(100,140),(170,95),(245,72),(330,82),(410,130),(458,200),
        (455,285),(416,362),(350,419),(260,445),(165,410),(95,347),(54,275)]
water = [[(0,0),(511,0),(511,200),*reversed(land[:7]),(0,210)],
         [(511,200),(511,285),(455,285),(458,200)],
         [(0,275),*land[12:5:-1],(511,285),(511,511),(0,511)],
         [(0,210),(60,210),(54,275),(0,275)]]
streets = [[(75,242),(438,242),(438,263),(75,263)],[(245,88),(266,88),(266,430),(245,430)]]
buildings = []
for x,y in [(150,165),(190,140),(290,132),(345,155),(390,190),(125,290),
            (175,320),(295,300),(350,320),(390,285),(205,370),(300,370)]:
    buildings.append([(x,y),(x+23,y),(x+23,y+20),(x,y+20)])
annotation = {'width':512,'height':512,'streets':streets,'water':water,'buildings':buildings}
image = Image.new('RGB',(512,512),'#246b88'); d=ImageDraw.Draw(image)
rng=random.Random(42)
for _ in range(1800):
    x,y=rng.randrange(512),rng.randrange(512)
    d.line((x,y,min(511,x+rng.randrange(2,8)),y),fill=rng.choice(['#32809a','#28738d','#36859a']))
d.polygon(land,fill='#709f60',outline='#dfbd79',width=8)
for poly in streets:d.polygon(poly,fill='#828e83',outline='#d9c28e',width=2)
for x in range(82,435,14):d.line((x,252,x+5,252),fill='#e9d4a0',width=2)
for y in range(94,428,14):d.line((255,y,255,y+5),fill='#e9d4a0',width=2)
for poly in buildings:
    x,y=poly[0];d.polygon(poly,fill='#9c6548',outline='#5c4b3b',width=2)
    d.polygon([(x-1,y+3),(x+11,y-5),(x+24,y+3),(x+12,y+10)],fill='#c57b52')
    d.rectangle((x+5,y+12,x+8,y+15),fill='#f5d28b');d.rectangle((x+15,y+12,x+18,y+15),fill='#f5d28b')
image.save(root/'example-map.png')
(root/'example-annotations.json').write_text(json.dumps(annotation,indent=2),encoding='utf-8')
