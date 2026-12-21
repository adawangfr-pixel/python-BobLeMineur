
import pygame
from collections import deque


class DemoController:

    def __init__(self, interval=550):
        self.interval = interval
        self.last_action_time = 0

    # 使用 BFS 寻找最近的可收集道具
    def find_path(self, grille, bob, targets, diamant, state, monster_lst):

        start = (bob[0], bob[1])
        targets = set(targets)

        if not targets:
            return None

        queue = deque()
        queue.append((start, None))

        visited = {start}

        directions = [
            (-1, 0, pygame.K_UP),
            (1, 0, pygame.K_DOWN),
            (0, -1, pygame.K_LEFT),
            (0, 1, pygame.K_RIGHT)
        ]

        monster_positions = set()

        for monster in monster_lst:
            if monster['state'] != 3:
                monster_positions.add(tuple(monster['pos']))

        while queue:

            current, first_key = queue.popleft()

            if current in targets:
                return first_key

            for dl, dc, key in directions:

                next_pos = (
                    current[0] + dl,
                    current[1] + dc
                )

                lig, col = next_pos

                # 地图边界
                if not (0 <= lig < len(grille)
                        and 0 <= col < len(grille[0])):
                    continue

                # 已经访问过
                if next_pos in visited:
                    continue

                # 岩石不可通行
                if grille[lig][col] == '1':
                    continue

                # 水中没有氧气时不可进入
                if grille[lig][col] == '3' and state['air'] <= 0:
                    continue

                # 避开钻石
                if next_pos == (diamant[0], diamant[1]):
                    continue

                # 避开存活的怪物
                if next_pos in monster_positions:
                    continue

                visited.add(next_pos)

                if first_key is None:
                    next_key = key
                else:
                    next_key = first_key

                queue.append((next_pos, next_key))

        return None

    # 自动控制 Bob
    def update(self, grille, bob, diamant, state,
               bomb_loc, oxygen_loc, monster_lst):

        current_time = pygame.time.get_ticks()

        # 控制移动频率
        if current_time - self.last_action_time < self.interval:
            return

        targets = set(bomb_loc) | set(oxygen_loc)

        # 寻找最近的道具
        next_key = self.find_path(
            grille,
            bob,
            targets,
            diamant,
            state,
            monster_lst
        )

        if next_key is None:
            return

        # 发送真实的 Pygame 键盘事件
        event = pygame.event.Event(
            pygame.KEYDOWN,
            key=next_key
        )

        pygame.event.post(event)

        self.last_action_time = current_time
