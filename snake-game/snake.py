import pygame
import random
import sys

# 初始化 Pygame
pygame.init()

# 游戏设置
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600
GRID_SIZE = 20
CELL_SIZE = WINDOW_WIDTH // GRID_SIZE

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
DARK_GREEN = (0, 150, 0)

class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        self.positions = [(GRID_SIZE // 2, GRID_SIZE // 2)]
        self.direction = (1, 0)
        self.grow = False

    def move(self):
        head = self.positions[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])

        # 检查边界碰撞
        if new_head[0] < 0 or new_head[0] >= GRID_SIZE or new_head[1] < 0 or new_head[1] >= GRID_SIZE:
            return False

        # 检查自身碰撞
        if new_head in self.positions:
            return False

        self.positions.insert(0, new_head)

        if not self.grow:
            self.positions.pop()
        else:
            self.grow = False

        return True

    def change_direction(self, direction):
        # 防止反向移动
        if (direction[0] * -1, direction[1] * -1) != self.direction:
            self.direction = direction

    def grow_snake(self):
        self.grow = True

    def draw(self, surface):
        for position in self.positions:
            x = position[0] * CELL_SIZE
            y = position[1] * CELL_SIZE
            pygame.draw.rect(surface, GREEN, (x, y, CELL_SIZE, CELL_SIZE))
            pygame.draw.rect(surface, DARK_GREEN, (x, y, CELL_SIZE, CELL_SIZE), 1)

class Food:
    def __init__(self):
        self.position = self.generate_position()

    def generate_position(self):
        return (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))

    def respawn(self, snake_positions):
        while True:
            self.position = self.generate_position()
            if self.position not in snake_positions:
                break

    def draw(self, surface):
        x = self.position[0] * CELL_SIZE
        y = self.position[1] * CELL_SIZE
        pygame.draw.rect(surface, RED, (x, y, CELL_SIZE, CELL_SIZE))

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("贪吃蛇游戏")
        self.clock = pygame.time.Clock()
        self.font = self._get_chinese_font()
        self.reset_game()

    def _get_chinese_font(self):
        # 尝试多种中文字体
        font_paths = [
            "SimHei.ttf",  # Windows
            "MSYH.TTC",    # Windows
            "pingfang.ttc",  # macOS
            "NotoSansCJK-Regular.ttc",  # 自带字体
            "/System/Library/Fonts/PingFang.ttc",  # macOS
            "/System/Library/Fonts/Helvetica.ttc",  # macOS fallback
        ]

        for path in font_paths:
            try:
                font = pygame.font.Font(path, 36)
                print(f"成功加载字体: {path}")
                return font
            except:
                continue

        # 如果都没有，使用默认字体
        print("未找到中文字体，使用默认字体")
        return pygame.font.Font(None, 36)

    def reset_game(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.game_over = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                else:
                    if event.key == pygame.K_UP:
                        self.snake.change_direction((0, -1))
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction((0, 1))
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction((-1, 0))
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction((1, 0))

        return True

    def update(self):
        if not self.game_over:
            if not self.snake.move():
                self.game_over = True
                return

            # 检查是否吃到食物
            if self.snake.positions[0] == self.food.position:
                self.snake.grow_snake()
                self.score += 10
                self.food.respawn(self.snake.positions)

    def draw(self):
        self.screen.fill(BLACK)

        # 绘制网格
        for i in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, (50, 50, 50), (i, 0), (i, WINDOW_HEIGHT))
        for i in range(0, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, (50, 50, 50), (0, i), (WINDOW_WIDTH, i))

        # 绘制游戏元素
        self.snake.draw(self.screen)
        self.food.draw(self.screen)

        # 绘制分数
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        if score_text:
            self.screen.blit(score_text, (10, 10))

        # 游戏结束画面
        if self.game_over:
            try:
                game_over_text = self.font.render("Game Over! Press SPACE to restart", True, WHITE)
                if game_over_text:
                    text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
                    self.screen.blit(game_over_text, text_rect)
            except:
                # 如果中文字体失败，显示简单的文本
                game_over_text = self.font.render("GAME OVER", True, WHITE)
                if game_over_text:
                    text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 20))
                    self.screen.blit(game_over_text, text_rect)

                restart_text = self.font.render("Press SPACE", True, WHITE)
                if restart_text:
                    text_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 20))
                    self.screen.blit(restart_text, text_rect)

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(10)  # 控制游戏速度

        pygame.quit()
        sys.exit()

# 运行游戏
if __name__ == "__main__":
    game = Game()
    game.run()