from pygame import *
from random import randint
import pygame_menu
init()
mixer.init()
#music_channel = mixer.Channel(0)
#player1_channel = mixer.Channel(1)
#player2_channel = mixer.Channel(2)
#other_channel = mixer.Channel(3) 
bounce = mixer.Sound('bounce.mp3')
hit = mixer.Sound('hit.mp3')
mixer.music.load('count_to_three.mp3')
#mixer.Channel.play()
ball_x = 640
ball_y = 280
ball_images = ['beaver.png', 'gaben.png']
ball_image = 'gaben.png'
trail_objects = sprite.Group()

class GameSprite(sprite.Sprite):
    def __init__(self, file, x, y, size_x, size_y):
        super().__init__()
        self.image = transform.scale(image.load(file),(size_x, size_y))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
    def reset(self):
        window.blit(self.image, (self.rect.x, self.rect.y))
class Trail(GameSprite):
    def __init__(self, file, x, y, size_x = 100, size_y = 100, alpha = 255):
        super().__init__(file, x,y, size_x, size_y)
        self.alpha = alpha
    def reset(self):
        self.alpha -= 1
        window.blit(self.image, (self.rect.x, self.rect.y))
        if self.alpha == 0:
            self.kill()

class Ball(GameSprite):
    def __init__(self, file, x, y, size_x = 100, size_y = 100, yspeed = 5, xspeed = -5, max_speed = 20, timer = 0, collision_timer = 0, x_tracker = -1, y_tracker = 1, player1_score = 0, player2_score = 0, total_rounds = 1, angle = 0):
        super().__init__(file, x,y, size_x, size_y)
        self.yspeed = yspeed
        self.xspeed = xspeed
        self.max_speed = max_speed
        self.timer = timer
        self.collision_timer = collision_timer
        self.x_tracker = x_tracker
        self.y_tracker = y_tracker
        self.player1_score = player1_score
        self.player2_score = player2_score
        self.total_rounds = total_rounds
        self.angle = angle
    def rotate_sprite(self):

        if not hasattr(sprite, 'original_image'):
            self.original_image = self.image.copy()
        

        self.rotated_image = transform.rotate(self.original_image, self.angle)

        self.center = self.rect.center

        self.image = self.rotated_image
        self.rect = self.rotated_image.get_rect()
        self.rect.center = self.center
        self.angle += 0.01 * self.xspeed
        if self.angle >= 360:
            self.angle = 0
    def move(self):
        self.rect.y += self.yspeed
        self.rect.x += self.xspeed
        #self.rotate_sprite()
        #trail = Trail(ball_image, ball_x -10, ball_y -10)   
        #trail_objects.add(trail)

        self.xspeed = self.xspeed + 0.001 * self.x_tracker * self.total_rounds 
        self.yspeed = self.yspeed + 0.001 * self.y_tracker * self.total_rounds 
    def player_collision_check(self):
        collisions = sprite.spritecollide(player1, balls, False)
        for collision in collisions:
                self.xspeed *= -1
                self.x_tracker *= -1
                self.collision_timer += 60
                hit.play()
        collisions = sprite.spritecollide(player2, balls, False)
        for collision in collisions:
                self.xspeed *= -1
                self.x_tracker *= -1
                self.collision_timer = 60
                hit.play()
    def wall_collision_check(self):
        if ball.rect.y >= 620 or ball.rect.y <= 0:
            self.yspeed *= -1
            self.y_tracker *= -1
            hit.play()
    def finish_round(self):
            self.rect.x = 640
            self.rect.y = 260
            self.timer = 180
            self.yspeed = 5 * self.y_tracker
            self.xspeed = 5 * self.x_tracker
            self.total_rounds += 1
            bounce.play()
    def goal_check(self):
        if self.rect.x >= 1280:
            self.finish_round()
            self.player1_score += 1
        if self.rect.x <=0:
            self.finish_round()
            self.player2_score += 1

        score_text = font_ui.render(str(self.player1_score) + ':' + str(self.player2_score), True,(255,255,255))


class Player(GameSprite):
    def __init__(self, file, x, y, size_x = 30, size_y = 250, speed = 5, max_speed = 20, number = 1):
        super().__init__(file, x,y, size_x, size_y)
        self.speed = speed
        self.max_speed = max_speed
        self.min_speed = speed
        self.number = number
    def move(self):
        buttons = mouse.get_pressed()
        keys = key.get_pressed()
        if self.number == 1:
            if keys[K_w]:
                if self.rect.y >= 0:
                    self.rect.y -= self.speed
            if keys[K_s]:
                if self.rect.y <= 520:
                    self.rect.y += self.speed
            if keys[K_LSHIFT]:
                if self.speed < self.max_speed:
                    self.speed += 0.2
            else:
                if self.speed > self.min_speed:
    
                    self.speed -= 0.2
        else:
            if keys[K_UP]:
                if self.rect.y >= 0:
                    self.rect.y -= self.speed
            if keys[K_DOWN]:
                if self.rect.y <= 520:
                    self.rect.y += self.speed
            if keys[K_RSHIFT]:
                if self.speed < self.max_speed:
                    self.speed += 0.2
            else:
                if self.speed > self.min_speed:
    
                    self.speed -= 0.2
trail_positions = []  # будет хранить (x, y, изображение, время_жизни)
 
def add_trail(ball, trail_list, lifetime=30):
 
    # Добавляем текущую позицию спрайта в список следов
    trail_list.append({
        'x': ball.rect.x,
        'y': ball.rect.y,
        'image': ball.image.copy(),  # копируем изображение
        'life': lifetime  # сколько еще жить
    })
 
def update_trail(trail_list):
    """
    Обновляет все следы (уменьшает время жизни)
    """
    for trail in trail_list[:]:  # проходим по копии списка
        trail['life'] -= 1
        if trail['life'] <= 0:
            trail_list.remove(trail)  # удаляем если время вышло
 
def draw_trail(trail_list, window):
    """
    Рисует все следы с эффектом затухания
    """
    for trail in trail_list:
        # Вычисляем прозрачность на основе оставшегося времени жизни
        alpha = int(255 * (trail['life'] / 30))  # 30 - начальное время жизни
 
        # Создаем копию изображения с прозрачностью
        faded_image = trail['image'].copy()
        faded_image.set_alpha(alpha)
 
        # Рисуем след
        window.blit(faded_image, (trail['x'], trail['y']))

window = display.set_mode((1280,720))
balls = sprite.Group()
player1 = Player('player1.jpg', 100, 360, 30, 200, 5, 20, 1)
player2 = Player('player1.jpg', 1180, 360, 30, 200, 5, 20, 2)
ball = Ball(ball_image, 640, 260)
balls.add(ball)
clock = time.Clock()
fps = 60
ping = False
background = transform.scale(image.load('galaxy.jpg'),(1280,720))
game = True
font_ui = font.SysFont("Arial", 72)

def start_the_game():
    global game
    trail_list = []
    game = True
    ball.rect.x =640
    ball.rect.y = 280
    player1.rect.x = 100
    player1.rect.y = 360
    player2.rect.x = 1180
    player2.rect.y = 360
    ball.total_rounds = 1
    ball.player1_score = 0
    ball.player2_score = 0
    ball.yspeed =5
    ball.xspeed = -5
    ball.timer = 120
    mixer.music.play(-1, 2)
    while game:
        
        clock.tick(fps)
        add_trail(ball, trail_list, lifetime=30)
        update_trail(trail_list)
        draw_trail(trail_list, window)

        ball.reset()
        score_text = font_ui.render(str(ball.player1_score) + ':' + str(ball.player2_score), True,(255,255,255))
        player1.reset()
        player2.reset()
        if ball.collision_timer == 0:
            ball.player_collision_check()
            
        else:
            ball.collision_timer -= 2
        if ball.timer == 0:
            ball.move()
            player1.move()
            player2.move()
        else:
            ball.timer -= 1
        ball.wall_collision_check()
        ball.goal_check()
        window.blit(score_text, (640, 25))
        display.update()
        window.blit(background, (0,0))
        trail_objects.update()
        for e in event.get():
            if e.type == QUIT:
                mixer.music.stop()
                game = False
            if e.type == KEYDOWN:
                if e.key == K_ESCAPE:
                    mixer.music.stop()
                    game = False






menu = pygame_menu.Menu(
    height=500,
    theme=pygame_menu.themes.THEME_DARK,
    title='pelmeni',
    width=500
)
 
user_name = menu.add.text_input('Введите ваше имя:')
menu.add.button('Запустить игру', start_the_game)
menu.add.button('Выйти', pygame_menu.events.EXIT)
menu.mainloop(window)
