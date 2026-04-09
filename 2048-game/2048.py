import pygame
import random
import sys
import time
import copy
from enum import Enum

# 初始化Pygame
pygame.init()

# 游戏配置
GRID_SIZE = 4
CELL_SIZE = 100
CELL_MARGIN = 10
WINDOW_WIDTH = GRID_SIZE * CELL_SIZE + (GRID_SIZE + 1) * CELL_MARGIN
WINDOW_HEIGHT = WINDOW_WIDTH + 120
FPS = 60
ANIMATION_DURATION = 0.12

# 颜色定义
COLORS = {
    'background': (187, 173, 160),
    'empty_cell': (205, 193, 180),
    'text_light': (249, 246, 242),
    'text_dark': (119, 110, 101),
    'score_bg': (187, 173, 160),
    'button': (143, 122, 102)
}

# 数字对应的颜色
TILE_COLORS = {
    0: (205, 193, 180),
    2: (238, 228, 218),
    4: (237, 224, 200),
    8: (242, 177, 121),
    16: (245, 149, 99),
    32: (246, 124, 95),
    64: (246, 94, 59),
    128: (237, 207, 114),
    256: (237, 204, 97),
    512: (237, 200, 80),
    1024: (237, 197, 63),
    2048: (237, 194, 46),
    4096: (60, 58, 50)
}

class Direction(Enum):
    LEFT = 'left'
    RIGHT = 'right'
    UP = 'up'
    DOWN = 'down'

class GridProcessor:
    """处理网格操作的类"""

    @staticmethod
    def move_left(grid):
        """向左移动网格"""
        moved = False
        result = []

        for row in grid:
            original_row = row[:]
            merged_row = GridProcessor._merge_row(row, from_left=True)
            result.append(merged_row)

            if merged_row != original_row:
                moved = True

        return result, moved

    @staticmethod
    def move_right(grid):
        """向右移动网格"""
        moved = False
        result = []

        for row in grid:
            original_row = row[:]
            merged_row = GridProcessor._merge_row(row, from_left=False)
            result.append(merged_row)

            if merged_row != original_row:
                moved = True

        return result, moved

    @staticmethod
    def move_up(grid):
        """向上移动网格"""
        # 转置矩阵，向左移动，再转置回来
        transposed = [list(row) for row in zip(*grid)]
        moved_result, moved = GridProcessor.move_left(transposed)
        return [list(row) for row in zip(*moved_result)], moved

    @staticmethod
    def move_down(grid):
        """向下移动网格"""
        # 转置矩阵，向右移动，再转置回来
        transposed = [list(row) for row in zip(*grid)]
        moved_result, moved = GridProcessor.move_right(transposed)
        return [list(row) for row in zip(*moved_result)], moved

    @staticmethod
    def _merge_row(row, from_left=True):
        """合并一行，返回合并后的结果"""
        filtered = [x for x in row if x != 0]

        # 合并相同数字
        merged = []
        i = 0
        while i < len(filtered):
            if i + 1 < len(filtered) and filtered[i] == filtered[i + 1]:
                merged.append(filtered[i] * 2)
                i += 2
            else:
                merged.append(filtered[i])
                i += 1

        # 根据方向填充零
        padding = [0] * (GRID_SIZE - len(merged))
        if from_left:
            return merged + padding
        else:
            return padding + merged

    @staticmethod
    def can_move(grid):
        """检查是否还能移动"""
        # 检查是否有空格
        for row in grid:
            if 0 in row:
                return True

        # 检查是否有相邻的相同数字
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE - 1):
                if grid[i][j] == grid[i][j + 1]:
                    return True
        for i in range(GRID_SIZE - 1):
            for j in range(GRID_SIZE):
                if grid[i][j] == grid[i + 1][j]:
                    return True

        return False

class AnimationManager:
    """管理动画的类"""

    def __init__(self):
        self.tiles = []
        self.start_time = 0
        self.duration = ANIMATION_DURATION

    def start_animation(self, direction, old_grid, new_grid, score_delta=0):
        """开始动画"""
        self.tiles = []
        self.start_time = time.time()

        # 记录所有移动的方块动画
        self._record_move_animation(direction, old_grid, new_grid)

    def _record_move_animation(self, direction, old_grid, new_grid):
        """记录移动动画 - 模拟 GridProcessor 的合并逻辑"""
        self.tiles = []

        # 为旧网格中的每个方块分配唯一 ID
        tile_ids = {}
        id_counter = 0
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if old_grid[row][col] != 0:
                    tile_ids[(row, col)] = id_counter
                    id_counter += 1

        # 定义获取某行/列的函数
        def get_line(line_index, axis):
            """获取一行或一列，返回 (位置列表, 值列表, 位置转换函数)"""
            positions = []
            values = []
            for i in range(GRID_SIZE):
                if axis == 0:  # 行
                    pos = (line_index, i)
                else:  # 列
                    pos = (i, line_index)
                if old_grid[pos[0]][pos[1]] != 0:
                    positions.append(pos)
                    values.append(old_grid[pos[0]][pos[1]])
            return positions, values

        # 定义位置转换函数
        def get_target_pos(target_index, axis, reverse=False):
            """获取目标位置"""
            if axis == 0:  # 行
                return (line_index, target_index if not reverse else GRID_SIZE - 1 - target_index)
            else:  # 列
                return (target_index if not reverse else GRID_SIZE - 1 - target_index, line_index)

        # 定义扫描顺序
        def get_scan_axis(direction):
            """返回扫描轴和是否反向"""
            if direction in ['left', 'right']:
                return 0, direction == 'right'
            else:  # up, down
                return 1, direction == 'down'

        # 定义扫描方向（左/上：正向，右/下：反向）
        scan_reverse = direction in ['right', 'down']

        axis, scan_reverse = get_scan_axis(direction)

        # 处理每一行/列
        for line_index in range(GRID_SIZE):
            positions, values = get_line(line_index, axis)

            if not values:
                continue

            # 模拟合并逻辑
            target_count = 0  # 目标位置计数
            idx = 0 if not scan_reverse else len(values) - 1
            idx_end = len(values) if not scan_reverse else -1
            idx_step = 1 if not scan_reverse else -1

            while idx != idx_end:
                current_pos = positions[idx]
                current_val = values[idx]

                has_merge = False
                if (not scan_reverse and idx + 1 < len(values) and values[idx] == values[idx + 1]) or \
                   (scan_reverse and idx - 1 >= 0 and values[idx] == values[idx - 1]):
                    # 发生合并
                    has_merge = True
                    other_idx = idx + 1 if not scan_reverse else idx - 1
                    other_pos = positions[other_idx]
                    other_val = values[other_idx]

                    # 两个方块都移动到同一个目标位置
                    target_idx = 0 if not scan_reverse else len(values) - target_count - 1
                    target_pos = get_target_pos(target_count, axis, scan_reverse)

                    self._add_tile_if_moved(current_val, current_pos, target_pos, merged=True,
                                            merged_value=current_val * 2, merged_target=target_pos)
                    self._add_tile_if_moved(other_val, other_pos, target_pos, merged=True,
                                            merged_value=current_val * 2, merged_target=target_pos)

                    idx += idx_step * 2
                else:
                    # 单独移动
                    target_idx = 0 if not scan_reverse else len(values) - target_count - 1
                    target_pos = get_target_pos(target_count, axis, scan_reverse)

                    self._add_tile_if_moved(current_val, current_pos, target_pos, merged=False)
                    idx += idx_step

                target_count += 1

    def _add_tile_if_moved(self, value, start_pos, target_pos, merged=False,
                           merged_value=None, merged_target=None):
        """如果位置变化，添加动画方块"""
        if start_pos != target_pos:
            tile = {
                'value': value,
                'start_row': start_pos[0],
                'start_col': start_pos[1],
                'target_row': target_pos[0],
                'target_col': target_pos[1],
                'row_offset': 0,
                'col_offset': 0,
                'merged': merged,
                'new_tile': False,
                'scale': 1.0
            }
            if merged:
                tile['merged_value'] = merged_value
                tile['merged_target'] = merged_target
            self.tiles.append(tile)

    def is_animating(self):
        """检查是否正在播放动画"""
        return time.time() - self.start_time < self.duration

    def get_progress(self):
        """获取动画进度（0-1）"""
        elapsed = time.time() - self.start_time
        return min(elapsed / self.duration, 1.0)

    def update(self):
        """更新动画"""
        if not self.is_animating():
            self.tiles = []
            return

        progress = self.get_progress()
        ease_progress = self.ease_out_cubic(progress)

        for tile in self.tiles:
            tile['row_offset'] = (tile['target_row'] - tile['start_row']) * ease_progress
            tile['col_offset'] = (tile['target_col'] - tile['start_col']) * ease_progress

            if tile['new_tile']:
                tile['scale'] = ease_progress

    def ease_out_cubic(self, t):
        """三次缓出函数"""
        return 1 - pow(1 - t, 3)

class Renderer:
    """负责渲染的类"""

    def __init__(self, screen, fonts):
        self.screen = screen
        self.fonts = fonts
        self.tile_positions_cache = {}

    def get_grid_position(self, row, col):
        """根据网格坐标获取像素坐标"""
        if (row, col) in self.tile_positions_cache:
            return self.tile_positions_cache[(row, col)]

        x = col * CELL_SIZE + (col + 1) * CELL_MARGIN
        y = row * CELL_SIZE + (row + 1) * CELL_MARGIN + 100
        self.tile_positions_cache[(row, col)] = (x, y)
        return x, y

    def get_font_for_value(self, value):
        """根据数字值获取字体"""
        if value < 10:
            return self.fonts['large'], COLORS['text_dark']
        elif value < 100:
            return self.fonts['large'], COLORS['text_dark']
        elif value < 1000:
            return self.fonts['medium'], COLORS['text_light']
        else:
            return self.fonts['small'], COLORS['text_light']

    def draw_tile(self, x, y, value, scale=1.0):
        """绘制单个方块"""
        color = TILE_COLORS.get(value, TILE_COLORS[0])

        if scale != 1.0:
            scaled_size = CELL_SIZE * scale
            margin = (CELL_SIZE - scaled_size) // 2
            pygame.draw.rect(self.screen, color,
                           (x + margin, y + margin, scaled_size, scaled_size),
                           border_radius=6)
        else:
            pygame.draw.rect(self.screen, color, (x, y, CELL_SIZE, CELL_SIZE), border_radius=6)

    def draw_tile_number(self, x, y, value):
        """绘制方块上的数字"""
        font, color = self.get_font_for_value(value)
        text = font.render(str(value), True, color)
        text_rect = text.get_rect(center=(x + CELL_SIZE // 2, y + CELL_SIZE // 2))
        self.screen.blit(text, text_rect)

    def draw_game(self, game_state, animation_manager):
        """绘制整个游戏界面"""
        # 清空屏幕
        self.screen.fill(COLORS['background'])

        # 更新动画
        if animation_manager.is_animating():
            animation_manager.update()

        # 绘制分数背景
        score_bg_rect = pygame.Rect(CELL_MARGIN, 10, WINDOW_WIDTH - 2 * CELL_MARGIN, 40)
        pygame.draw.rect(self.screen, COLORS['score_bg'], score_bg_rect, border_radius=6)

        # 绘制分数
        score_label = self.fonts['small'].render("分数", True, COLORS['text_dark'])
        score_value = self.fonts['medium'].render(str(game_state['score']), True, COLORS['text_dark'])
        self.screen.blit(score_label, (CELL_MARGIN + 10, score_bg_rect.centery - 10))
        self.screen.blit(score_value, (CELL_MARGIN + 80, score_bg_rect.centery - 15))

        # 绘制最佳分数
        best_score_text = self.fonts['small'].render("最佳: 0", True, COLORS['text_dark'])
        self.screen.blit(best_score_text, (WINDOW_WIDTH - 150, score_bg_rect.centery - 10))

        # 绘制游戏标题
        title_text = self.fonts['large'].render("2048", True, COLORS['text_dark'])
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 35))
        self.screen.blit(title_text, title_rect)

        # 绘制游戏网格背景
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                x, y = self.get_grid_position(i, j)
                color = TILE_COLORS[0]
                pygame.draw.rect(self.screen, color, (x, y, CELL_SIZE, CELL_SIZE), border_radius=6)

        # 绘制所有方块
        # 先记录所有动画方块的实际位置
        animating_positions = set()
        for tile in animation_manager.tiles:
            if tile['scale'] > 0:
                actual_row = int(tile['start_row'] + tile['row_offset'])
                actual_col = int(tile['start_col'] + tile['col_offset'])
                animating_positions.add((actual_row, actual_col))

        # 绘制静态方块（不在动画中的位置）
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                if game_state['grid'][i][j] != 0:
                    if (i, j) not in animating_positions:
                        x, y = self.get_grid_position(i, j)
                        self.draw_tile(x, y, game_state['grid'][i][j])
                        self.draw_tile_number(x, y, game_state['grid'][i][j])

        # 绘制动画中的方块
        for tile in animation_manager.tiles:
            if tile['scale'] > 0:
                actual_row = tile['start_row'] + tile['row_offset']
                actual_col = tile['start_col'] + tile['col_offset']
                x, y = self.get_grid_position(actual_row, actual_col)

                # 确定要显示的值：如果是合并方块且动画接近结束，显示合并后的值
                value_to_show = tile['value']
                if tile.get('merged', False):
                    progress = animation_manager.get_progress()
                    # 动画最后20%显示合并后的值
                    if progress > 0.8:
                        value_to_show = tile.get('merged_value', tile['value'])

                self.draw_tile(x, y, value_to_show, tile['scale'])
                self.draw_tile_number(x, y, value_to_show)

        # 绘制操作说明
        help_text = self.fonts['small'].render("使用方向键或WASD移动，按R键重新开始", True, COLORS['text_dark'])
        help_rect = help_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 20))
        self.screen.blit(help_text, help_rect)

        # 绘制游戏结束或获胜信息
        if game_state['game_over'] or game_state['game_won']:
            self._draw_game_over_overlay(game_state)

    def _draw_game_over_overlay(self, game_state):
        """绘制游戏结束覆盖层"""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((255, 255, 255))
        self.screen.blit(overlay, (0, 0))

        # 绘制半透明背景
        info_rect = pygame.Rect(WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 - 80, 300, 160)
        pygame.draw.rect(self.screen, COLORS['background'], info_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLORS['text_dark'], info_rect, width=2, border_radius=10)

        if game_state['game_over']:
            game_over_text = self.fonts['large'].render("游戏结束!", True, COLORS['text_dark'])
            restart_text = self.fonts['medium'].render("按R键或方向键重新开始", True, COLORS['text_dark'])
        else:
            game_over_text = self.fonts['large'].render("恭喜获胜!", True, COLORS['text_dark'])
            restart_text = self.fonts['medium'].render("按R键继续游戏", True, COLORS['text_dark'])

        game_over_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 30))
        restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30))

        self.screen.blit(game_over_text, game_over_rect)
        self.screen.blit(restart_text, restart_rect)

class Game2048:
    def __init__(self):
        # 初始化屏幕
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("2048游戏")
        self.clock = pygame.time.Clock()

        # 初始化字体
        self._init_fonts()

        # 初始化组件
        self.grid_processor = GridProcessor()
        self.animation_manager = AnimationManager()
        self.renderer = Renderer(self.screen, self.fonts)

        # 游戏状态
        self.game_state = {
            'grid': [[0] * GRID_SIZE for _ in range(GRID_SIZE)],
            'score': 0,
            'game_over': False,
            'game_won': False,
            'previous_score': 0
        }

        # 初始化游戏
        self.reset_game()

        # 记录帧时间
        self.last_frame_time = 0

    def _init_fonts(self):
        """初始化字体"""
        self.fonts = {}

        # 定义字体路径候选列表（按优先级排序）
        font_candidates = [
            # macOS 字体
            ("/System/Library/Fonts/PingFang.ttc", "PingFang SC"),  # 简体中文
            ("/System/Library/Fonts/PingFang.ttc", "PingFang TC"),  # 繁体中文
            ("/System/Library/Fonts/STHeiti Light.ttc", None),
            ("/System/Library/Fonts/STHeiti Medium.ttc", None),
            # Linux 字体
            ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", None),
            ("/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf", None),
            # Windows 字体
            ("C:\\Windows\\Fonts\\msyh.ttc", "Microsoft YaHei"),
            ("C:\\Windows\\Fonts\\simhei.ttf", None),
        ]

        # 尝试加载中文字体
        font_loaded = False
        for font_path, font_name in font_candidates:
            try:
                if font_name:
                    # .ttc 文件包含多个字体，尝试指定字体名称
                    # pygame.font.Font 不支持直接选择 .ttc 中的字体
                    # 使用 pygame.font.SysFont 尝试系统字体
                    self.fonts['large'] = pygame.font.SysFont(font_name, 48)
                    self.fonts['medium'] = pygame.font.SysFont(font_name, 36)
                    self.fonts['small'] = pygame.font.SysFont(font_name, 24)
                else:
                    # 直接加载字体文件
                    self.fonts['large'] = pygame.font.Font(font_path, 48)
                    self.fonts['medium'] = pygame.font.Font(font_path, 36)
                    self.fonts['small'] = pygame.font.Font(font_path, 24)
                font_loaded = True
                break
            except Exception:
                continue

        # 如果中文字体加载失败，尝试使用系统默认的中文字体
        if not font_loaded:
            try:
                # 尝试使用系统字体
                system_fonts = [
                    "PingFang SC", "PingFang TC", "STHeiti",
                    "Microsoft YaHei", "SimHei", "WenQuanYi Zen Hei"
                ]
                for sys_font in system_fonts:
                    try:
                        self.fonts['large'] = pygame.font.SysFont(sys_font, 48)
                        self.fonts['medium'] = pygame.font.SysFont(sys_font, 36)
                        self.fonts['small'] = pygame.font.SysFont(sys_font, 24)
                        font_loaded = True
                        break
                    except Exception:
                        continue
            except Exception:
                pass

        # 最后的回退：使用默认字体
        if not font_loaded:
            self.fonts['large'] = pygame.font.Font(None, 48)
            self.fonts['medium'] = pygame.font.Font(None, 36)
            self.fonts['small'] = pygame.font.Font(None, 24)

    def reset_game(self):
        """重置游戏"""
        self.game_state = {
            'grid': [[0] * GRID_SIZE for _ in range(GRID_SIZE)],
            'score': 0,
            'game_over': False,
            'game_won': False,
            'previous_score': 0
        }
        self.add_new_tile()
        self.add_new_tile()

    def get_empty_cells(self):
        """获取所有空单元格的位置"""
        return [(i, j) for i in range(GRID_SIZE)
                for j in range(GRID_SIZE) if self.game_state['grid'][i][j] == 0]

    def add_new_tile(self):
        """在空白位置添加新数字（90%概率是2，10%概率是4）"""
        empty_cells = self.get_empty_cells()
        if empty_cells:
            i, j = random.choice(empty_cells)
            self.game_state['grid'][i][j] = 2 if random.random() < 0.9 else 4

    def move(self, direction):
        """移动方块"""
        if self.game_state['game_over'] or self.game_state['game_won']:
            return False

        # 保存移动前的状态
        old_grid = copy.deepcopy(self.game_state['grid'])
        old_score = self.game_state['score']

        # 根据方向移动
        if direction == Direction.LEFT:
            self.game_state['grid'], moved = self.grid_processor.move_left(self.game_state['grid'])
        elif direction == Direction.RIGHT:
            self.game_state['grid'], moved = self.grid_processor.move_right(self.game_state['grid'])
        elif direction == Direction.UP:
            self.game_state['grid'], moved = self.grid_processor.move_up(self.game_state['grid'])
        elif direction == Direction.DOWN:
            self.game_state['grid'], moved = self.grid_processor.move_down(self.game_state['grid'])

        if moved:
            # 开始动画
            self.animation_manager.start_animation(
                direction.value,
                old_grid,
                self.game_state['grid'],
                self.game_state['score'] - old_score
            )

            # 添加新方块
            self.add_new_tile()

            # 检查是否获胜
            if any(2048 in row for row in self.game_state['grid']):
                self.game_state['game_won'] = True

            # 检查是否游戏结束
            if not self.grid_processor.can_move(self.game_state['grid']):
                self.game_state['game_over'] = True

        return moved

    def handle_input(self):
        """处理输入"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                # 重新开始
                if event.key == pygame.K_r:
                    self.reset_game()
                # 游戏中的移动控制
                elif not self.game_state['game_over'] and not self.game_state['game_won']:
                    direction = self._get_direction_from_key(event.key)
                    if direction:
                        self.move(direction)
                # 游戏结束后按方向键重新开始
                elif self.game_state['game_over'] or self.game_state['game_won']:
                    if event.key in [pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
                                   pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s]:
                        self.reset_game()
                        direction = self._get_direction_from_key(event.key)
                        if direction:
                            self.move(direction)

        return True

    def _get_direction_from_key(self, key):
        """从键盘按键获取移动方向"""
        direction_map = {
            pygame.K_LEFT: Direction.LEFT, pygame.K_a: Direction.LEFT,
            pygame.K_RIGHT: Direction.RIGHT, pygame.K_d: Direction.RIGHT,
            pygame.K_UP: Direction.UP, pygame.K_w: Direction.UP,
            pygame.K_DOWN: Direction.DOWN, pygame.K_s: Direction.DOWN
        }
        return direction_map.get(key)

    def run(self):
        """运行游戏主循环"""
        running = True
        while running:
            # 控制动画更新频率
            current_time = time.time()
            if current_time - self.last_frame_time >= 1.0 / FPS:
                self.last_frame_time = current_time
                running = self.handle_input()
                self.renderer.draw_game(self.game_state, self.animation_manager)
                pygame.display.flip()

            self.clock.tick(FPS)

# 主程序
if __name__ == "__main__":
    game = Game2048()
    game.run()