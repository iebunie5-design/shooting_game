import pygame
import random

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("My Pygame Window")

#음악추가
pygame.mixer.music.load("game.mp3")
pygame.mixer.music.set_volume(0.2)
pygame.mixer.music.play(-1)

# 점수
score = 0
font = pygame.font.SysFont(None, 40)
result = None

# 목숨(하트)
life = 3        # 목숨
inv_end = 0     # 무적 끝 시간(ms)
inv_time = 1000 # 무적 시간(ms)

# 이미지1-전투기
air_size = 60
air_img = pygame.image.load('air.png')
air_img = pygame.transform.scale(air_img, (air_size, air_size))

air_x = WIDTH // 2
air_y = HEIGHT - 80
speed = 5

# 이미지2-행성1
stone_size = 40
stone_img = pygame.image.load('stone.png')
stone_img = pygame.transform.scale(stone_img, (stone_size, stone_size))

stone_x = random.randint(0, WIDTH - stone_size)
stone_y = 0
stone_speed = random.randint(3, 6)

# 이미지3-행성2
stone_size1 = 40
stone_img1 = pygame.image.load('stone1.png')
stone_img1 = pygame.transform.scale(stone_img1, (stone_size1, stone_size1))

stone1_x = random.randint(0, WIDTH - stone_size1)
stone1_y = -200            # 처음엔 위쪽에서 늦게 등장
stone1_speed = random.randint(3, 6)

# 미사일
m_w, m_h = 6, 14
m_speed = 10
m = []

running = True
clock = pygame.time.Clock()

while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.mixer.music.stop()
            running = False

        # 미사일 발사
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                mx = air_x + air_size // 2 - m_w // 2
                my = air_y
                m.append(pygame.Rect(mx, my, m_w, m_h))

    # 전투기 움직이기
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        air_x -= speed
    if keys[pygame.K_RIGHT]:
        air_x += speed

    air_x = max(0, min(WIDTH - air_size, air_x))

    # 행성 내려오기
    stone_y += stone_speed
    stone1_y += stone1_speed

    # 화면 아래로 나가면 다시 위에서 랜덤 생성
    if stone_y > HEIGHT:
        stone_y = 0
        stone_x = random.randint(0, WIDTH - stone_size)
        stone_speed = random.randint(3, 6)

    if stone1_y > HEIGHT:
        stone1_y = -200  # 늦게 등장 유지
        stone1_x = random.randint(0, WIDTH - stone_size1)
        stone1_speed = random.randint(3, 6)

    # 화면 그리기
    screen.fill((0, 0, 0))

    # 충돌용 Rect 만들기 (매 프레임 최신 위치로)
    stone_rect = pygame.Rect(stone_x, stone_y, stone_size, stone_size)
    stone1_rect = pygame.Rect(stone1_x, stone1_y, stone_size1, stone_size1)
    air_rect = pygame.Rect(air_x, air_y, air_size, air_size)

    # 전투기-행성 충돌 (목숨 감소 + 무적)
    now = pygame.time.get_ticks()

    if now >= inv_end:
        if air_rect.colliderect(stone_rect) or air_rect.colliderect(stone1_rect):
            life -= 1
            inv_end = now + inv_time

            # 충돌한 행성 리셋(겹쳐서 연속 충돌 방지)
            if air_rect.colliderect(stone_rect):
                stone_y = 0
                stone_x = random.randint(0, WIDTH - stone_size)
                stone_speed = random.randint(3, 6)

            if air_rect.colliderect(stone1_rect):
                stone1_y = -200
                stone1_x = random.randint(0, WIDTH - stone_size1)
                stone1_speed = random.randint(3, 6)

    # 전투기 그리기 (무적 시간 동안 깜빡이기)
    if now < inv_end:
        if (now // 100) % 2 == 0:
            screen.blit(air_img, (air_x, air_y))
    else:
        screen.blit(air_img, (air_x, air_y))

    # 미사일 이동 + 화면 밖 제거 + 충돌 처리
    for mi in m[:]:
        mi.y -= m_speed

        # 화면 밖 제거
        if mi.bottom < 0:
            m.remove(mi)
            continue

        # 충돌(행성1)
        if mi.colliderect(stone_rect):
            m.remove(mi)
            score += 1
            stone_y = 0
            stone_x = random.randint(0, WIDTH - stone_size)
            stone_speed = random.randint(3, 6)
            continue

        # 충돌(행성2)
        if mi.colliderect(stone1_rect):
            m.remove(mi)
            score += 2
            stone1_y = -200  # 늦게 등장 유지
            stone1_x = random.randint(0, WIDTH - stone_size1)
            stone1_speed = random.randint(3, 6)
            continue

    # ✅ 성공/실패 판정은 “프레임당 1번” (for문 밖!)
    if result is None and score > 5:
        result = "Success"
        pygame.mixer.music.stop()
    if result is None and life <= 0:
        result = "Fail"
        pygame.mixer.music.stop()

    # 미사일 그리기
    for mi in m:
        pygame.draw.rect(screen, (255, 0, 0), mi)

    # 행성 그리기
    screen.blit(stone_img, (stone_x, stone_y))
    screen.blit(stone_img1, (stone1_x, stone1_y))

    # 점수 표시
    score_text = font.render(f"Score : {score}", True, (250, 0, 0))
    screen.blit(score_text, (10, 10))

    # 목숨 표시
    life_text = font.render(f"Life : {life}", True, (255, 255, 255))
    screen.blit(life_text, (10, 50))

    # 결과 화면
    if result == "Success":
        screen.fill((0, 0, 0))
        show_text = font.render("Game Success!!", True, (0, 255, 0))
        screen.blit(show_text, (WIDTH // 2 - show_text.get_width() // 2,
                                HEIGHT // 2 - show_text.get_height() // 2))
        pygame.display.flip()
        pygame.time.delay(1500)
        running = False

    elif result == "Fail":
        screen.fill((0, 0, 0))
        show_text = font.render("Game Fail!!", True, (255, 0, 0))
        screen.blit(show_text, (WIDTH // 2 - show_text.get_width() // 2,
                                HEIGHT // 2 - show_text.get_height() // 2))
        pygame.display.flip()
        pygame.time.delay(1500)
        running = False

    pygame.display.flip()

pygame.quit()
