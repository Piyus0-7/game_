import pygame
import os
from os.path import join
from random import randint , uniform
import math
pygame.init()
width , height =  900 , 600 
spaceship_vellocity  = 10

fps = 60
window = pygame.display.set_mode((width,height))
pygame.display.set_caption("Space shooter")
star_image = pygame.image.load(os.path.join("images","star.png")).convert_alpha()
laser_image = pygame.image.load(os.path.join("images","Laser.png")).convert_alpha()
stone_image = pygame.image.load(os.path.join("images","meteor.png")).convert_alpha()
all_sprites = pygame.sprite.Group()
player_sprite = pygame.sprite.Group()
laser_group = pygame.sprite.Group()
stone_sprite = pygame.sprite.Group()
meteror_event = pygame.event.custom_type()
pygame.time.set_timer(meteror_event,500)
font = pygame.font.SysFont("Arial" , 40)
pygame.mixer.music.load(os.path.join("audio" ,"background.wav"))
pygame.mixer.music.play(-1)
hit_ = pygame.mixer.Sound(os.path.join("audio" , "explosion.wav"))
laser_ = pygame.mixer.Sound(os.path.join("audio" , "laser.wav"))
explosion_frame = [pygame.image.load(join('images' , 'explosion' , f'{i}.png')) for i in range(21)]
over = pygame.mixer.Sound(os.path.join("audio" , "hiten.ogg"))
  

#_______________font__________________________________
def text():
     current_time = pygame.time.get_ticks() // 100
     text_surf = font.render(str(current_time),True , (255,255,255))
     text_rect = text_surf.get_frect(midbottom = (width / 2 , height - 50))
     pygame.draw.rect(window , (255,255,255) , text_rect.inflate(16,16).move(0,-2),5, 8) 
     window.blit(text_surf,text_rect)
     
     

# ______________draw__________________________________
def draw():
        window.fill('#3a2e3f')
        all_sprites.draw(window)
        
# ______________________player_________________________
class player(pygame.sprite.Sprite):
     def __init__(self,group):
          super().__init__(group)
          self.image = pygame.image.load(os.path.join("images" , "player.png")).convert_alpha()
          self.image = pygame.transform.scale(self.image,(70,60))
          self.rect = self.image.get_frect(center = (width // 2 , height // 2))
          self.player_direction = pygame.math.Vector2()
          self.player_speed = 300
          self.can_shoot = True
          self.timer = 0
          self.cooldown = 500
          # self.rotaion = 0
     def laser_timer(self):
          if not self.can_shoot:
               start_timer = pygame.time.get_ticks()
               if start_timer - self.timer >= self.cooldown:
                    self.can_shoot = True
     def update(self,dt):
               keys = pygame.key.get_pressed()
               right = keys[pygame.K_RIGHT] and self.rect.right < width
               left = keys[pygame.K_LEFT] and self.rect.left > 0
               bottom = keys[pygame.K_DOWN] and self.rect.bottom < height
               up = keys[pygame.K_UP] and self.rect.top > 0 
               self.player_direction.x = int(right) - int(left)
               self.player_direction.y = int(bottom) - int(up)
               self.player_direction = self.player_direction.normalize() if self.player_direction else self.player_direction
               self.rect.center += self.player_direction*self.player_speed*dt 
               just = pygame.key.get_just_pressed()    
               if just[pygame.K_SPACE] and self.can_shoot:
                    self.can_shoot = False
                    self.timer = pygame.time.get_ticks()
                    laser(laser_image,self.rect.midbottom,(all_sprites,laser_group))  
                    laser_.play()           
               self.laser_timer()

               # self.rotaion += 20 * dt
               # self.image = pygame.transform.rotozoom(self.orginal_image , self.rotaion,1)
#_______________________stars_______________________
class star(pygame.sprite.Sprite):
     def __init__(self, groups,image):
          super().__init__(groups)
          self.image = image
          self.rect = self.image.get_frect(center = (randint(0,width),randint(0,height)))
     
# ______________________laser__________________________
class laser(pygame.sprite.Sprite):
     def __init__(self,surf , pos , groups):
          super().__init__(groups)
          self.image = surf
          self.rect = self.image.get_frect(midbottom = pos)

     def update(self,dt):
          self.rect.centery -= 400*dt
          if self.rect.bottom < 0:
               self.kill()
          

#_______________________stone_________________________
class stone(pygame.sprite.Sprite):
     def __init__(self,image,pos,groups):
          super().__init__(groups)
          self.orginal = image
          self.image = image
          self.rect = self.image.get_frect(center=pos)
          self.timer = pygame.time.get_ticks()
          self.life = 3000
          self.direction = pygame.Vector2(uniform(-0.5,0.5),1)
          self.speed = randint(400,500)
          self.rotate_speed = randint(30,50)
          self.rotate = 0


     def update(self,dt):
          self.rect.center += self.direction * self.speed * dt
          if pygame.time.get_ticks() - self.timer >= self.life:
               self.kill()

          self.rotate += self.rotate_speed*dt
          self.image  = pygame.transform.rotozoom(self.orginal  , self.rotate , 1)
          self.rect = self.image.get_frect(center =self.rect.center )


#_______________________hit effect_____________________
class explosion(pygame.sprite.Sprite):
     def __init__(self,frames,pos,groups):
          super().__init__(groups)
          self.frames = frames
          self.frame_index = 0
          self.image = self.frames[self.frame_index]
          self.rect = self.image.get_frect(center = pos)

     def update(self, dt):
          self.frame_index += 30*dt
          if self.frame_index < len(self.frames):
               self.image = self.frames[int(self.frame_index)]
          else:
               self.kill()
#_______________________collision______________________
def collision(player_rect):
     global run 
     collision_sprite = pygame.sprite.spritecollide(player_rect,stone_sprite,True,pygame.sprite.collide_mask)
     if collision_sprite :
          run = False
          over.play()

# ______________________game loop______________________
def main():
    global run
    clock = pygame.time.Clock()
    for i in range(20):
         star(all_sprites,star_image)
    player_rect = player(all_sprites)
#     stone_rect = meteor.get_frect(center= (width//2 , height // 2))
    run = True
    while run:
        dt = clock.tick() / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:     
                run = False
            if event.type == meteror_event:
                 x,y = randint(0,width) , randint(-200,-100)
                 stone(stone_image,(x,y),(all_sprites,stone_sprite))

            
        all_sprites.update(dt)
        for laser in laser_group:
             hit = pygame.sprite.spritecollide(laser,stone_sprite,True)
             if hit:
                  laser.kill()
                  hit_.play()
                  explosion(explosion_frame,laser.rect.midtop,all_sprites)  
        draw() 
        text()
        collision(player_rect)
        pygame.display.update()

    pygame.quit()
main()
