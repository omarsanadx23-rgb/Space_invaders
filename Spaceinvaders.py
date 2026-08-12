import random
import pygame
from pygame import mixer
from pygame.locals import *

pygame.mixer.pre_init(44100, -16, 2, 2048)
pygame.init()
mixer.init()
#clock fps
clock = pygame.time.Clock()
clock.tick(60)
#setupscreen
Screen_width = 600
Screen_height = 800
#game vars
rows =5
cols =5
alien_cooldown = 1000
last_alien_shot = pygame.time.get_ticks()
game_start_countdown = 3
last_count = pygame.time.get_ticks()
game_over = 0

screen = pygame.display.set_mode((Screen_width, Screen_height))
pygame.display.set_caption("Space Invaders")
#define fonts
font30 = pygame.font.SysFont("Constantia", 30)
font40 = pygame.font.SysFont("Constantia", 40)


#load sounds
explosion_fx = pygame.mixer.Sound("explosion.wav")
explosion_fx.set_volume(0.25)
explosion2_fx = pygame.mixer.Sound("explosion2.flac")
explosion2_fx.set_volume(0.25)
laser_fx = pygame.mixer.Sound("laser1.wav")

#define colors
red = pygame.Color(255, 0, 0)
green = pygame.Color(0, 255, 0)
white = pygame.Color(255, 255, 255)



#loadbackground
bg_original = pygame.image.load("bg.jpg")
bg = pygame.transform.scale(bg_original, (Screen_width, Screen_height ))

def draw_bg():
    screen.blit(bg, (0,0))

#def function for text
def draw_text(text,font,text_col,x,y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))

#creating spaceship
class Spaceship(pygame.sprite.Sprite):
    def __init__(self,x,y,health):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("ship1.png")
        self.image = pygame.transform.scale(self.image, (60, 60))
        self.rect = self.image.get_rect()
        self.rect.center = (x,y)
        self.hp_Start = health
        self.hp_remaining = health
        self.last_shot = pygame.time.get_ticks()
        self.mask = pygame.mask.from_surface(self.image)

    def update(self):
        speed = 6 #sppeed of ship
        cooldown = 500
        game_over = 0
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= speed
        if keys[pygame.K_RIGHT] and self.rect.right < Screen_width:
            self.rect.x += speed
        #record time
        time_now = pygame.time.get_ticks()
        #shooting
        if keys[pygame.K_SPACE] and time_now - self.last_shot > cooldown:
            laser_fx.play()
            bullet = Bullets(self.rect.centerx,self.rect.top)
            bullet_group.add(bullet)
            self.last_shot = time_now


        #update mask




        #dreaw healthbar
        pygame.draw.rect(screen, red, (self.rect.x, (self.rect.bottom + 10),self.rect.width,15))
        if self.hp_remaining > 0:
            pygame.draw.rect(screen, green, (self.rect.x, (self.rect.bottom + 10), int(self.rect.width * (self.hp_remaining / self.hp_Start)), 15))
        elif self.hp_remaining <= 0:
            explosion = Explosion(self.rect.centerx, self.rect.centery, 3)
            explosion_group.add(explosion)
            self.kill()
            game_over-=1
        return game_over

#create the pew pew lol XD
class Bullets(pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("bullet1.png")
        self.image = pygame.transform.rotate(self.image, 90)
        self.image = pygame.transform.scale(self.image, (60, 60))
        self.rect = self.image.get_rect()
        self.rect.center = (x,y)
    def update(self):
        self.rect.y -= 8
        if self.rect.bottom > Screen_height:
            self.kill()
        if pygame.sprite.spritecollide(self, alien_group, True):
            self.kill()
            explosion_fx.play()
            explosion = Explosion(self.rect.centerx,self.rect.centery,2)
            explosion_group.add(explosion)

#aliens
class Aliens(pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("alien"+str(random.randint(1,6))+".png").convert()
        self.image.set_colorkey((0, 0, 0))
        self.image = pygame.transform.scale(self.image, (40, 40))
        self.rect = self.image.get_rect()
        self.rect.center = (x,y)
        self.move_counter = 0
        self.move_direction =1
    def update(self):
        self.rect.x += self.move_direction
        self.move_counter += 1
        if abs(self.move_counter) > 75:
            self.move_direction *= -1
            self.move_counter *=  self.move_direction


#alienbullets class
class Alien_Bullets(pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("alienbullet.png")
        self.image = pygame.transform.rotate(self.image, -90)
        self.image = pygame.transform.scale(self.image, (60, 60))
        self.rect = self.image.get_rect()
        self.rect.center = (x,y)
    def update(self):
        self.rect.y += 5
        if self.rect.top > Screen_height:
            self.kill()
        if pygame.sprite.spritecollide(self, Spaceship_group, False, pygame.sprite.collide_mask):
            self.kill()
            explosion2_fx.play()
            spaceship.hp_remaining -= 1
            explosion = Explosion(self.rect.centerx, self.rect.centery, 1)
            explosion_group.add(explosion)

 #explosion class
class Explosion(pygame.sprite.Sprite):
    def __init__(self,x,y,size):
        pygame.sprite.Sprite.__init__(self)
        self.images = []
        for num in range(1,7):
            img = pygame.image.load(f"frame{num}.png")
            if size == 1:
                img = pygame.transform.scale(img, (20, 20))
            if size == 2:
                img = pygame.transform.scale(img, (40, 40))
            if size == 3:
                img = pygame.transform.scale(img, (160, 160))
            #add img to list
            self.images.append(img)
            self.index = 0
            self.image = self.images[self.index]
            self.rect = self.image.get_rect()
            self.rect.center = (x,y)
            self.counter = 0
    def update(self):
        explosion_speed = 3
        self.counter += 1
        if self.counter >=explosion_speed and self.index< len(self.images) -1:
            self.counter =0
            self.index+=1
            self.image = self.images[self.index]
        #if animation is complete kill
        if self.index >= len(self.images) -1 and self.counter >= explosion_speed:
            self.kill()




#groups of sprite
bullet_group = pygame.sprite.Group()
Spaceship_group = pygame.sprite.Group()
alien_group = pygame.sprite.Group()
Alien_Bullets_group = pygame.sprite.Group()
explosion_group = pygame.sprite.Group()




def create_alien():
    #loop creating aliens and spacing them
    for row in range(rows):
        for item in range(cols):
            alien = Aliens(100+item * 100,100+ row *70)
            alien_group.add(alien)

create_alien()




spaceship = Spaceship(int(Screen_width/2),Screen_height -100,3)
Spaceship_group.add(spaceship)
running = True
while running:
    clock.tick(60)
    draw_bg()
    if game_start_countdown ==0:

     #create random alien bullets
     time_now = pygame.time.get_ticks()
     #shoot
     if time_now - last_alien_shot >alien_cooldown and len(alien_group) >0 :
        attacking_alien = random.choice(alien_group.sprites())
        alien_bullet =  Alien_Bullets(attacking_alien.rect.centerx,attacking_alien.rect.bottom)
        Alien_Bullets_group.add(alien_bullet)
        last_alien_shot = time_now


     if len(alien_group) == 0:
         game_over = 1

     if game_over == 0:
          # update spaceship
          game_over = spaceship.update()
          # update bulletgroup
          bullet_group.update()
          alien_group.update()
          Alien_Bullets_group.update()
     else:
          if game_over == -1 :
              draw_text("GAME OVER!", font30, white, int(Screen_width / 2 - 90), int(Screen_height / 2 + 50))
          if game_over == 1 :
              draw_text("YOU WIN!", font30, white, int(Screen_width / 2 - 90), int(Screen_height / 2 + 50))







    if game_start_countdown >0:
        draw_text("GET READY!",font30,white,int(Screen_width/2 -90),int(Screen_height/2 +50))
        draw_text(str(game_start_countdown), font30, white, int(Screen_width / 2 - 10), int(Screen_height / 2 + 100))
        count_timer = pygame.time.get_ticks()
        if count_timer - last_alien_shot >1000:
            game_start_countdown -= 1
            last_alien_shot = count_timer



    #explosion up
    explosion_group.update()
    #drawig my groups
    Spaceship_group.draw(screen)
    bullet_group.draw(screen)
    alien_group.draw(screen)
    Alien_Bullets_group.draw(screen)
    explosion_group.draw(screen)
    pygame.display.update()

    #event handler
    for event in pygame.event.get():

        if event.type == QUIT:
            running = False



pygame.quit()