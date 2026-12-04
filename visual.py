from pathlib import Path
import pygame as pg

class Visual:
    def __init__(self):
        pg.init()
        self.screen = pg.display.set_mode((1000, 650))
        pg.display.set_caption('Путь к Прислужнику войны')
        self.clock = pg.time.Clock()
        self.assets = Path(__file__).parent / 'assets'
        self.cache = {}
        self.fonts = {}
        self.player = self.enemy = None
        self.log = []

    def message(self, *args, **kwargs):
        print(*args, **kwargs)
        self.log.extend(str(' '.join(map(str, args))).splitlines())
        self.log = [s for s in self.log if s.strip()][-4:]

    def text(self, s, x, y, size=22, color=(240,230,208), center=False):
        if size not in self.fonts:
            self.fonts[size] = pg.font.SysFont('arial,dejavusans', size)
        img = self.fonts[size].render(str(s), True, color)
        self.screen.blit(img, img.get_rect(center=(x,y)) if center else (x,y))

    def image(self, path, rect, fit=True):
        if path not in self.cache:
            self.cache[path] = pg.image.load(str(self.assets / path)).convert_alpha()
        img = self.cache[path]
        r = pg.Rect(rect)
        if fit:
            scale = min(r.w/img.get_width(), r.h/img.get_height())
            size = (max(1,int(img.get_width()*scale)),max(1,int(img.get_height()*scale)))
        else: size = r.size
        img = pg.transform.scale(img,size)
        self.screen.blit(img,img.get_rect(center=r.center))

    def panel(self, r):
        pg.draw.rect(self.screen,(25,22,29),r)
        pg.draw.rect(self.screen,(142,111,70),r,2)

    def bar(self, x,y,w,label,value,total,color):
        self.text(f'{label}: {value}/{total}',x,y-24,20)
        pg.draw.rect(self.screen,(48,39,44),(x,y,w,19))
        pg.draw.rect(self.screen,color,(x,y,int(w*max(0,min(1,value/max(1,total)))),19))
        pg.draw.rect(self.screen,(185,155,105),(x,y,w,19),2)

    def events(self):
        for e in pg.event.get():
            if e.type == pg.QUIT or (e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE):
                pg.quit(); raise SystemExit
            yield e

    def wait(self, draw, buttons, enter=False, ms=None):
        start = pg.time.get_ticks()
        while True:
            draw()
            pg.display.flip()
            for e in self.events():
                if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                    for i,r in enumerate(buttons,1):
                        if r.collidepoint(e.pos): return str(i)
                if e.type == pg.KEYDOWN:
                    if e.unicode in ('1','2','3') and int(e.unicode)<=len(buttons): return e.unicode
                    if enter and e.key == pg.K_RETURN: return '1'
            if ms is not None and pg.time.get_ticks()-start >= ms: return ''
            self.clock.tick(30)

    def name(self):
        name = ''
        pg.key.start_text_input()
        while True:
            self.screen.fill((23,20,27))
            self.text('Путь к Прислужнику войны',500,160,40,center=True)
            self.text('Как вас зовут?',500,275,28,center=True)
            self.panel((260,310,480,55))
            self.text(name or 'Герой',500,337,28,center=True)
            self.text('Enter — начать игру',500,420,22,center=True)
            pg.display.flip()
            for e in self.events():
                if e.type == pg.TEXTINPUT: name = (name+e.text)[:24]
                if e.type == pg.KEYDOWN:
                    if e.key == pg.K_BACKSPACE: name=name[:-1]
                    if e.key == pg.K_RETURN:
                        pg.key.stop_text_input(); return name
            self.clock.tick(30)

    def fight(self, p,e,turn,state='idle',damage=None):
        self.player,self.enemy=p,e
        kind,bg = {'Гигантская крыса':('rat','dungeon'),'Скелет':('skeleton','crypt'),'Гоблин':('goblin','forest'),'Воин':('warrior','fortress'),'Дух войны':('war_spirit','fortress'),'Прислужник войны':('boss','boss_hall')}[e.name]
        if getattr(e,'enraged',False): kind='boss_enraged'
        buttons=[pg.Rect(30+i*322,550,300,75) for i in range(3)]
        def draw():
            self.screen.fill((20,18,24))
            self.image('backgrounds/'+bg+'.png',(0,145,1000,330),False)
            self.panel((12,10,480,130)); self.panel((508,10,480,130))
            self.text(f'{p.name} | Ур. {p.level}',25,16,24)
            self.bar(25,65,300,'HP',p.hp,p.max_hp,(174,42,49))
            self.bar(25,111,300,'EXP',p.exp,p.exp_next,(45,120,190))
            self.text(f'Зелья: {p.potions}',340,60,21)
            self.text(f'Урон: {p.get_total_damage()}',340,87,18)
            self.text(f'Броня: {p.get_total_armor()}%',340,110,18)
            self.text(e.name,525,16,24)
            self.bar(525,65,440,'HP',e.hp,e.max_hp,(174,42,49))
            self.text(f'Броня: {e.armor}%  |  Ход {turn}',525,105,20)
            self.image('sprites/player_'+state+'.png',(125,210,270,240))
            self.image('sprites/'+kind+'.png',(610,210,270,240))
            if e.next_move:
                self.image('icons/'+e.next_move['type']+'.png',(730,150,45,45))
                self.text(e.intent_text(),745,200,17,center=True)
            if damage:
                side,n=damage
                self.text(str(n),750 if side=='enemy' else 250,230,42,(255,100,90),True)
            self.panel((12,475,976,65))
            for i,s in enumerate(self.log[-2:]): self.text(s,25,480+i*26,18)
            for i,(r,key,label) in enumerate(zip(buttons,['attack','potion','defend'],['Атака','Зелье','Защита']),1):
                self.image('buttons/'+key+'.png',r,False)
                self.panel((r.x+65,r.bottom-29,r.w-130,27))
                self.text(f'{i}. {label}',r.centerx,r.bottom-16,19,center=True)
        return self.wait(draw,buttons if damage is None and state=='idle' else [],ms=None if damage is None and state=='idle' else 650)

    def cards(self,title,items,background=None):
        n=len(items); w=270; gap=25; start=(1000-(n*w+(n-1)*gap))//2
        buttons=[pg.Rect(start+i*(w+gap),195,w,350) for i in range(n)]
        def draw():
            self.screen.fill((22,19,27))
            if background: self.image(background,(0,0,1000,650),False)
            self.panel((30,20,940,80)); self.text(title,500,60,32,center=True)
            for i,(r,(label,art)) in enumerate(zip(buttons,items),1):
                self.panel(r); self.image(art,(r.x+30,r.y+15,w-60,205))
                words=label.split(); lines=['']
                for word in words:
                    if len(lines[-1])+len(word)>24: lines.append(word)
                    else: lines[-1]+=(' ' if lines[-1] else '')+word
                for j,line in enumerate(lines): self.text(line,r.centerx,r.y+240+j*24,19,center=True)
                self.text(str(i),r.centerx,r.bottom-20,21,center=True)
        return self.wait(draw,buttons)

    def scene(self, art, title, lines, final=False):
        button=pg.Rect(340,565,320,55)
        def draw():
            self.screen.fill((20,18,25)); self.image('screens/'+art+'.png',(60,15,880,380))
            self.text(title,500,410,32,center=True)
            for i,s in enumerate(lines): self.text(s,500,450+i*28,22,center=True)
            self.panel(button); self.text('Выход' if final else 'Продолжить',500,592,24,center=True)
        self.wait(draw,[button],enter=True)
        if final: pg.quit()
