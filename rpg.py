import pygame as pg
import random
from pathlib import Path
import mechanics as m

ROOT = Path(__file__).parent
W,H = 1000,700
pg.init()
screen=pg.display.set_mode((W,H))
pg.display.set_caption('Путь к Прислужнику войны')
clock=pg.time.Clock()
fonts={n:pg.font.SysFont('dejavusans,arial',n,bold=True) for n in (16,20,24,32,42)}
cache={}
def image(name):
    if name not in cache: cache[name]=pg.image.load(str(ROOT/'assets'/ (name+'.png'))).convert_alpha()
    return cache[name]
def art(name,rect,flip=False,fit=False):
    r=pg.Rect(rect); im=image(name)
    if fit:
        k=min(r.w/im.get_width(),r.h/im.get_height()); size=(max(1,int(im.get_width()*k)),max(1,int(im.get_height()*k)))
    else: size=r.size
    im=pg.transform.scale(im,size)
    if flip: im=pg.transform.flip(im,True,False)
    screen.blit(im,im.get_rect(midbottom=r.midbottom))
def text(s,x,y,n=20,color=(245,231,211),center=False):
    im=fonts[n].render(str(s),True,color); screen.blit(im,im.get_rect(midtop=(x,y)) if center else (x,y))
def panel(r):
    pg.draw.rect(screen,(24,23,32),r); pg.draw.rect(screen,(154,119,79),r,2)
def bar(label,value,maximum,x,y,w,color):
    text(f'{label}  {value}/{maximum}',x,y,16)
    pg.draw.rect(screen,(46,39,48),(x,y+23,w,16)); pg.draw.rect(screen,color,(x,y+23,int(w*max(0,min(1,value/maximum))),16)); pg.draw.rect(screen,(170,140,110),(x,y+23,w,16),2)

ENEMIES={'Гигантская крыса':('rat','dungeon',155),'Скелет':('skeleton','crypt',230),'Гоблин':('goblin','forest',205),'Воин':('warrior','fortress',250),'Дух войны':('war_spirit','forest',270),'Прислужник войны':('boss','boss_hall',320)}
PERKS={'hp':('perk_hp','Здоровье','+12 макс. HP'),'dmg':('perk_damage','Сила','+2 к урону'),'armor':('armor','Броня','+4% защиты'),'potion':('potion','Алхимия','+1 зелье')}
class Game:
    def __init__(self): self.reset()
    def reset(self):
        self.p=m.Player(); self.rage=0; self.state='battle'; self.pending=[]; self.boss=False; self.start_enemy()
    def start_enemy(self,boss=False):
        self.e=m.make_boss() if boss else m.spawn_enemy(self.p); self.e.choose_move(); self.state='battle'; self.turn=1; self.pose='idle'; self.message='Враг преграждает путь!'; self.damage=[]; self.until=0
    def act(self,i):
        if self.state!='battle': return
        p,e=self.p,self.e; self.damage=[]; self.pose='idle'; old=e.hp; hp=p.hp; heavy=e.next_move['type']=='heavy'; self.message=''
        if i==0: p.attack(e); self.pose='attack'
        elif i==1:
            if not p.use_potion(): self.message='Зелье недоступно'; return
        elif i==2: p.defend(); self.pose='defend'
        elif i==3:
            if self.rage<100: self.message='Ярость ещё не накоплена'; return
            self.rage=0; e.take_damage(p.get_total_damage()*2); self.pose='attack'
        if old!=e.hp: self.damage.append((f'-{old-e.hp}',760,300,(255,100,90)))
        if e.is_alive():
            e.execute_move(p); self.rage=min(100,self.rage+20); self.damage.append((f'-{hp-p.hp}',245,300,(255,100,90)))
            if self.pose=='idle': self.pose='hurt'
            self.message='Тяжёлый удар врага!' if heavy else 'Враг атакует!'; e.choose_move()
        p.defending=False; self.turn+=1; self.until=pg.time.get_ticks()+650
        if not p.is_alive(): self.state='game_over'
        elif not e.is_alive():
            if self.boss: self.state='victory'
            else: self.reward()
    def reward(self):
        p=self.p; cards=[]
        for kind,items,field,current in [('weapon',m.WEAPONS,'damage',p.weapon),('armor',m.ARMORS,'armor',p.armor_item)]:
            opts=[v for v in items if v['lvl']<=p.level and v['lvl']<15 and v[field]>current[field]]
            if opts:
                v=random.choice(opts); cards.append((kind,v,v['name'],f"+{v[field]} урона" if kind=='weapon' else f"{v[field]}% защиты"))
        while len(cards)<3:
            n=2+sum(c[0]=='potion' for c in cards); cards.append(('potion',n,'Зелья',f'Количество: {n}'))
        random.shuffle(cards); self.cards=cards; self.state='reward'
    def choose(self,i):
        p=self.p
        if self.state=='reward':
            if i>=len(self.cards): return
            kind,v,_,_=self.cards[i]
            if kind=='weapon': p.equip_weapon(v)
            elif kind=='armor': p.equip_armor(v)
            else: p.potions+=v
            p.exp+=self.e.exp_reward
            while p.exp>=p.exp_next:
                p.exp-=p.exp_next; p.level+=1; p.exp_next+=10; p.max_hp+=20; p.hp=p.max_hp
                if p.level%2==0: self.pending.append(p.level)
            self.next_stage()
        elif self.state=='perk':
            if i>=2: return
            k=self.options[i]
            if k=='hp': p.max_hp+=12; p.hp+=12
            elif k=='dmg': p.damage+=2
            elif k=='armor': p.armor+=4
            else: p.potions+=1
            self.next_stage()
        elif self.state=='level_15':
            if i==0: p.equip_weapon({'name':'Меч войны','damage':60})
            elif i==1: p.equip_armor({'name':'Доспехи войны','armor':45})
            else: return
            self.boss=True; self.start_enemy(True)
    def next_stage(self):
        if self.pending:
            self.perk_level=self.pending.pop(0); self.options=random.sample(list(PERKS),2); self.state='perk'
        elif self.p.level>=15: self.state='level_15'
        else: self.start_enemy()
    def buttons(self):
        if self.state=='battle': return [pg.Rect(30+i*240,600,220,75) for i in range(4)]
        if self.state in ('reward','perk','level_15'):
            n=3 if self.state=='reward' else 2; return [pg.Rect((W-n*230)//2+i*230+10,330 if self.state=='level_15' else 210,210,300 if self.state!='level_15' else 280) for i in range(n)]
        return [pg.Rect(375,600,250,65)]
    def click(self,i):
        if self.state=='battle': self.act(i)
        elif self.state in ('reward','perk','level_15'): self.choose(i)
        else: self.reset()
    def draw(self):
        screen.fill((16,15,23)); p,e=self.p,self.e; rs=self.buttons(); mouse=pg.mouse.get_pos()
        if self.state=='battle':
            sprite,bg,size=ENEMIES[e.name]; art('backgrounds/'+bg,(0,145,W,430)); panel((0,0,W,145)); panel((0,575,W,125))
            text(f'{p.name}  •  Уровень {p.level}',25,8,24); bar('HP',p.hp,p.max_hp,25,40,285,(190,42,50)); bar('EXP',p.exp,p.exp_next,25,85,285,(224,171,45)); bar('Ярость',self.rage,100,335,40,190,(239,106,38)); art('icons/heal',(335,88,35,35)); text(f'Зелья: {p.potions}',378,92,20)
            text(e.name,570,8,24); bar('HP',e.hp,e.max_hp,570,40,400,(190,42,50)); text(f'Броня: {e.armor}%  |  Ход {self.turn}',570,95,16)
            if pg.time.get_ticks()>self.until: self.pose='idle'; self.damage=[]
            art('sprites/player_'+self.pose,(115,300,260,245),fit=True)
            if getattr(e,'enraged',False): sprite='boss_enraged'
            art('sprites/'+sprite,(620,545-size,300,size),flip=True,fit=True)
            heavy=e.next_move['type']=='heavy'; art('icons/'+('heavy' if heavy else 'attack'),(745,185,55,55)); text('Тяжёлый удар' if heavy else 'Атака',772,244,16,(255,184,100),True)
            for s,x,y,c in self.damage: text(s,x,y,32,c,True)
            text(self.message,500,550,16,center=True)
            for i,(r,key,label) in enumerate(zip(rs,['attack','potion','defend','rage'],['Атака','Зелье','Защита','Ярость'])):
                art('buttons/'+key,r); pg.draw.rect(screen,(28,25,31),(r.x+65,r.y+17,r.w-82,r.h-34)); text(f'{i+1}. {label}',r.x+139,r.y+23,20,center=True)
                if i==3 and self.rage<100: pg.draw.rect(screen,(95,95,95),r,3)
        elif self.state in ('reward','perk','level_15'):
            if self.state=='level_15':
                art('screens/level_15',(0,0,W,315)); text('Выберите один артефакт войны',500,285,24,center=True); entries=[('weapon','Меч войны','+60 урона'),('armor','Доспехи войны','45% защиты')]
            else:
                text('Выберите награду' if self.state=='reward' else f'Уровень {self.perk_level}: выберите перк',500,70,42,center=True)
                entries=[(k,title,desc) for k,v,title,desc in self.cards] if self.state=='reward' else [PERKS[k] for k in self.options]
            for i,(r,(key,title,desc)) in enumerate(zip(rs,entries)):
                art('cards/'+key,r); pg.draw.rect(screen,(220,194,157),(r.x+12,r.y+int(r.h*.59),r.w-24,int(r.h*.30)))
                words=title.split(); lines=[''];
                for word in words:
                    if len(lines[-1])+len(word)>17 and lines[-1]: lines.append(word)
                    else: lines[-1]+=(' ' if lines[-1] else '')+word
                for j,line in enumerate(lines): text(line,r.centerx,r.y+int(r.h*.60)+j*21,16,(48,30,26),True)
                text(desc,r.centerx,r.y+int(r.h*.80),16,(48,30,26),True); text(str(i+1),r.centerx,r.bottom+8,20,center=True)
        else:
            art('screens/'+self.state,(0,50,W,480)); text('Победа!' if self.state=='victory' else 'Вы пали в бою',500,535,32,center=True); panel(rs[0]); text('Играть заново',500,616,24,center=True)
        for r in rs:
            if r.collidepoint(mouse): pg.draw.rect(screen,(255,218,139),r,3)

def main():
    game=Game()
    while True:
        for event in pg.event.get():
            if event.type==pg.QUIT or (event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE): pg.quit(); return
            if event.type==pg.MOUSEBUTTONDOWN and event.button==1:
                for i,r in enumerate(game.buttons()):
                    if r.collidepoint(event.pos): game.click(i); break
            if event.type==pg.KEYDOWN:
                if event.key in (pg.K_1,pg.K_2,pg.K_3,pg.K_4):
                    i=event.key-pg.K_1
                    if i<len(game.buttons()): game.click(i)
                elif event.key==pg.K_RETURN and game.state in ('victory','game_over'): game.reset()
        game.draw(); pg.display.flip(); clock.tick(60)
if __name__=='__main__': main()
