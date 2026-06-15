from pygame import *
from random import randint

init()

""" функція генерації труб """
def generate_pipes(count, pipe_width=140, gap=280, min_height=50, max_height=440, distance=350):
    pipes = []
    start_x = window_size[0]
    for i in range(count):
        height = randint(min_height, max_height)
        top_pipe = Rect(start_x, 0, pipe_width, height)
        bottom_pipe = Rect(start_x, height + gap, pipe_width, window_size[1] - (height + gap))
        pipes.append({"top": top_pipe, "bottom": bottom_pipe, "scored": False})
        start_x += distance
    return pipes

def restart():
    global pipes, score, lose
    pipes.clear()
    pipes = generate_pipes(10)
    score = 0
    player.rect.y = int(window_size[1] // 2)
    player.gravity = 0
    lose = False


""" змінні """
window_size = 1200, 800
menu = True
run = True
lose = False
FPS = 60
pipes = generate_pipes(10)
score = 0



""" оформлення """
bird_frames = [
    transform.scale(image.load("bird1.png"), (100, 100)),
    transform.scale(image.load("bird2.png"), (100, 100)),
    transform.scale(image.load("bird3.png"), (100, 100))
]

pipe_img = transform.scale(image.load("pipe.png"), (330, 800))
pipe_img_flipped = transform.flip(pipe_img, False, True)
bg_img = transform.scale(image.load("background.png"), window_size)

# картинки для старту та програшу
start_img = transform.scale(image.load("start_screen.png"), window_size)
lose_img = transform.scale(image.load("lose_screen.png"), window_size)

window = display.set_mode(window_size)
clock = time.Clock()
font.init()

""" клас гравця """
class Player:
    def __init__(self):
        self.rect = Rect(int(window_size[0] * 0.2), int(window_size[1] // 2), 100, 100)
        self.frames = bird_frames
        self.frame_index = 0
        self.image = self.frames[self.frame_index]
        self.gravity = 0
        self.jump_strength = -12
        self.animation_timer = 0

    def draw(self):
        window.blit(self.image, (self.rect.x, self.rect.y))

    def animate(self):
        self.animation_timer += 1
        if self.animation_timer >= 6:
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.image = self.frames[self.frame_index]
            self.animation_timer = 0

    def move(self):
        keys = key.get_pressed()
        if keys[K_SPACE]:
            self.gravity = self.jump_strength
        self.gravity += 1
        self.rect.y += self.gravity

        if self.rect.y < 0:
            self.rect.y = 0
            self.gravity = 0

    def check_collision(self, rect):
        return self.rect.inflate(-30, -30).colliderect(rect)

    def update(self):
        self.animate()
        self.draw()
        self.move()

player = Player()


""" ігровий цикл """
while run:
    for e in event.get():
        if e.type == QUIT:
            run = False
        # старт гри після кліку мишкою
        if e.type == MOUSEBUTTONDOWN and menu:
            menu = False
        # перезапуск після програшу
        if e.type == KEYDOWN and lose and e.key == K_r:
            restart()

    # стартовий екран
    if menu:
        window.blit(start_img, (0, 0))
        start_text = font.SysFont('Robot', 50).render('', True, (0, 0, 0))
        window.blit(start_text, (window_size[0] // 3.2, window_size[1] // 1.8))
        display.update()
        clock.tick(FPS)
        continue

    # фон гри
    window.blit(bg_img, (0, 0))

    if not lose:
        player.update()

        for pipe in pipes[:]:
            top_pipe = pipe["top"]
            bottom_pipe = pipe["bottom"]

            top_pipe.x -= 6
            bottom_pipe.x -= 6

            window.blit(pipe_img_flipped, (top_pipe.x, top_pipe.y - (pipe_img_flipped.get_height() - top_pipe.height)))
            window.blit(pipe_img, (bottom_pipe.x, bottom_pipe.y))

            if top_pipe.x <= -150:
                pipes.remove(pipe)

            if player.check_collision(top_pipe.inflate(-80, -80)) or player.check_collision(bottom_pipe.inflate(-80, -80)):
                lose = True

            if not pipe["scored"] and top_pipe.right < player.rect.left:
                score += 1
                pipe["scored"] = True

        if len(pipes) <= 3:
            pipes += generate_pipes(5)

        # рахунок у лівому верхньому куті
        score_text = font.SysFont('Robot', 50).render(f'{score}', True, (0, 0, 0))
        window.blit(score_text, (20, 20))

    # екран програшу — без написів "ти програв" і "натисни R"
    if lose:
        window.blit(lose_img, (0, 0))
        score_text = font.SysFont('Robot', 60).render(f'{score}', True, (255, 255, 255))
        window.blit(score_text, (20, 20))

    display.update()
    clock.tick(FPS)
