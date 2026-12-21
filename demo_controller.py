
import heapq
import pygame
from collections import deque


# 四个方向：(行变化, 列变化, 对应按键)
DIRECTIONS = [
    (-1, 0, pygame.K_UP),
    (1, 0, pygame.K_DOWN),
    (0, -1, pygame.K_LEFT),
    (0, 1, pygame.K_RIGHT)
]

# ----- 路线代价（只影响 AI 选路，不改变游戏规则）
WATER_COST = 3       # 进水消耗氧气，尽量少走
DANGER_COST = 6      # 怪物旁边的格子，尽量避开
DIG_COST = 2         # 钻石要推进的土需要先挖开
OPEN_COST = 15       # 挖开会连通怪物活动区域的土，尽量推迟
ROCK_COST = 25       # 岩石只能用炸弹炸开，代价很高

# ----- 与怪物相关的行为参数
SAFE_DISTANCE = 2    # Bob 不主动走到离怪物这么近（曼哈顿距离）的格子
FLEE_INTERVAL = 250  # 被怪物追赶时的反应间隔（毫秒），比怪物的 500 毫秒快
BLOCKED_LIMIT = 3000 # 被怪物挡路超过这么久（毫秒）：用炸弹对付怪物
DASH_LIMIT = 8000    # 没有炸弹且被挡路超过这么久：冒险通过

# ----- 与 Mineur_v4.py 中 WAIT 保持一致（用于预测怪物位置和炸弹爆炸时间）
MONSTER_ACTION = 500
BOMB_IGNITE = 2000


class DemoController:

    def __init__(self, interval=550, case=40, offset_x=0, offset_y=0):
        self.interval = interval
        self.last_action_time = 0
        # 地图格子大小和偏移量：点燃炸弹时模拟鼠标点击要用
        self.case = case
        self.offset_x = offset_x
        self.offset_y = offset_y
        # AI 状态
        self.phase = None
        self.plan = []             # 钻石路线：[(按键, Bob新位置, 钻石新位置, 岩石格或None), ...]
        self.plan_start = None     # 执行计划下一步前应有的 (Bob位置, 钻石位置)
        self.bomb_task = None      # 炸弹任务（炸岩石或炸怪物）
        self.no_dig = set()        # 挖不到的土（钻石不能推进去）
        self.blocked_since = None  # 从何时开始被怪物挡路
        self.dig_target = None     # 正在去挖的土（挖开前不改变目标，避免来回走）
        self.grille = None         # 当前地图（move() 检查氧气时用）
        self.state = None

    # 使用 BFS 寻找最近的可收集道具（原有函数，保留）
    def find_path(self, grille, bob, targets, diamant, state, monster_lst):

        start = (bob[0], bob[1])
        targets = set(targets)

        if not targets:
            return None

        queue = deque()
        queue.append((start, None))

        visited = {start}

        monster_positions = set()

        for monster in monster_lst:
            if monster['state'] != 3:
                monster_positions.add(tuple(monster['pos']))

        while queue:

            current, first_key = queue.popleft()

            if current in targets:
                return first_key

            for dl, dc, key in DIRECTIONS:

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

    # ================= 辅助函数 =================

    def set_phase(self, phase):
        if phase != self.phase:
            self.phase = phase
            print("[AI]", phase)

    def press(self, key):
        # 发送真实的 Pygame 键盘事件，由主循环按游戏规则处理
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))

    def click_cell(self, cell):
        # 模拟鼠标左键点击某个格子（点燃炸弹）
        x = self.offset_x + cell[1] * self.case + self.case // 2
        y = self.offset_y + cell[0] * self.case + self.case // 2
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(x, y)))

    def alive(self, monster_lst):
        return [m for m in monster_lst if m['state'] != 3 and m['health'] > 0]

    def monster_distance(self, pos, monster_lst):
        # 到最近的活怪物的曼哈顿距离
        dists = [abs(pos[0] - m['pos'][0]) + abs(pos[1] - m['pos'][1])
                 for m in self.alive(monster_lst)]
        return min(dists) if dists else 99

    def danger_cells(self, monster_lst):
        # 活怪物所在格及其上下左右
        cells = set()
        for m in self.alive(monster_lst):
            cells.add(tuple(m['pos']))
            for dl, dc, _ in DIRECTIONS:
                cells.add((m['pos'][0] + dl, m['pos'][1] + dc))
        return cells

    def monster_region(self, grille, monster_lst):
        # 怪物能走到的格子（与怪物连通的通道'0'和水'3'）
        region = set(tuple(m['pos']) for m in self.alive(monster_lst))
        queue = deque(region)
        while queue:
            l, c = queue.popleft()
            for dl, dc, _ in DIRECTIONS:
                n = (l + dl, c + dc)
                if (0 <= n[0] < len(grille) and 0 <= n[1] < len(grille[0])
                        and n not in region and grille[n[0]][n[1]] in ('0', '3')):
                    region.add(n)
                    queue.append(n)
        return region

    def chased(self, bob, monster_lst):
        # 有怪物正在追赶/攻击 Bob，且离得很近
        for m in self.alive(monster_lst):
            if m['state'] in (1, 2):
                if abs(bob[0] - m['pos'][0]) + abs(bob[1] - m['pos'][1]) <= 3:
                    return True
        return False

    def blast_zone(self, pos):
        return {(pos[0] + i, pos[1] + j) for i in [-1, 0, 1] for j in [-1, 0, 1]}

    def zone_inside(self, grille, pos):
        # 3x3 爆炸范围不碰到地图外圈（外圈岩石被炸开后，游戏的怪物巡逻会越界）
        return 2 <= pos[0] <= len(grille) - 3 and 2 <= pos[1] <= len(grille[0]) - 3

    def move(self, key, bob, monster_lst):
        # 走一步；如果这一步会走到离怪物太近的地方，就原地等待
        for dl, dc, k in DIRECTIONS:
            if k == key:
                dest = (bob[0] + dl, bob[1] + dc)
        # 没有氧气时绝不进水（否则游戏判定淹死）
        if (self.grille is not None and 0 <= dest[0] < len(self.grille)
                and 0 <= dest[1] < len(self.grille[0])
                and self.grille[dest[0]][dest[1]] == '3' and self.state['air'] <= 0):
            self.plan = []
            return False
        here = self.monster_distance((bob[0], bob[1]), monster_lst)
        there = self.monster_distance(dest, monster_lst)
        now = pygame.time.get_ticks()
        if there <= SAFE_DISTANCE and there < here:
            if self.blocked_since is None:
                self.blocked_since = now
            # 没有炸弹又等了太久：冒险通过
            if now - self.blocked_since < DASH_LIMIT:
                return False
        self.blocked_since = None
        self.press(key)
        return True

    def step_to(self, grille, bob, targets, diamant, state, monster_lst, block_monsters=True):
        # 带代价的寻路（Dijkstra），返回第一步的按键
        # 通行规则与 find_path 相同：岩石、钻石、怪物不可进入，没氧气不进水
        targets = set(targets)
        start = (bob[0], bob[1])
        if not targets or start in targets:
            return None
        monsters = {tuple(m['pos']) for m in monster_lst} if block_monsters else set()
        danger = self.danger_cells(monster_lst)
        region = self.monster_region(grille, monster_lst)
        dist = {start: 0}
        heap = [(0, 0, start, None)]
        counter = 0
        while heap:
            cost, _, cur, first_key = heapq.heappop(heap)
            if cost > dist[cur]:
                continue
            if cur in targets:
                return first_key
            for dl, dc, key in DIRECTIONS:
                l, c = cur[0] + dl, cur[1] + dc
                if not (0 <= l < len(grille) and 0 <= c < len(grille[0])):
                    continue
                cell = grille[l][c]
                if cell == '1' or (l, c) in monsters or (l, c) == (diamant[0], diamant[1]):
                    continue
                if cell == '3' and state['air'] <= 0:
                    continue
                step = 1
                if cell == '3':
                    step += WATER_COST
                if cell == '2':
                    step += 1
                    if any((l + a, c + b) in region for a, b, _ in DIRECTIONS):
                        step += OPEN_COST
                if (l, c) in danger and (l, c) not in targets:
                    step += DANGER_COST
                if (l, c) not in dist or cost + step < dist[(l, c)]:
                    dist[(l, c)] = cost + step
                    counter += 1
                    heapq.heappush(heap, (cost + step, counter, (l, c), first_key or key))
        return None

    def monster_walk(self, grille, diamant, monster_lst, limit=8):
        # 怪物走到各格子的步数（只能走通道'0'和水'3'，不能穿过钻石；怪物不会挖土）
        dist = {}
        queue = deque()
        for m in self.alive(monster_lst):
            dist[tuple(m['pos'])] = 0
            queue.append(tuple(m['pos']))
        while queue:
            cur = queue.popleft()
            if dist[cur] >= limit:
                continue
            for dl, dc, _ in DIRECTIONS:
                n = (cur[0] + dl, cur[1] + dc)
                if (n not in dist and 0 <= n[0] < len(grille) and 0 <= n[1] < len(grille[0])
                        and grille[n[0]][n[1]] in ('0', '3') and n != (diamant[0], diamant[1])):
                    dist[n] = dist[cur] + 1
                    queue.append(n)
        return dist

    def flee(self, grille, bob, diamant, state, monster_lst):
        # 被追赶时：先找不进水的逃跑路线（节省氧气），找不到再允许进水
        return (self.flee_search(grille, bob, diamant, state, monster_lst, use_water=False)
                or self.flee_search(grille, bob, diamant, state, monster_lst, use_water=True))

    def flee_search(self, grille, bob, diamant, state, monster_lst, use_water):
        # 走向 8 步内能到达、怪物最难走到的格子（不穿过怪物和钻石）
        # 用怪物的实际步数而不是直线距离，避免逃进死胡同
        walk = self.monster_walk(grille, diamant, monster_lst)
        monsters = {tuple(m['pos']) for m in monster_lst}
        start = (bob[0], bob[1])
        best = (walk.get(start, 9), 0)
        best_key = None
        queue = deque([(start, None, 0)])
        seen = {start}
        while queue:
            cur, first_key, steps = queue.popleft()
            if steps >= 8:
                continue
            for dl, dc, key in DIRECTIONS:
                l, c = cur[0] + dl, cur[1] + dc
                n = (l, c)
                if n in seen or not (0 <= l < len(grille) and 0 <= c < len(grille[0])):
                    continue
                if grille[l][c] == '1' or n in monsters or n == (diamant[0], diamant[1]):
                    continue
                if grille[l][c] == '3' and (state['air'] <= 0 or not use_water):
                    continue
                if self.monster_distance(n, monster_lst) <= 1:
                    continue
                seen.add(n)
                k = first_key or key
                score = (walk.get(n, 9), -steps)
                if score > best:
                    best, best_key = score, k
                queue.append((n, k, steps + 1))
        if best_key is None:
            return False
        self.press(best_key)
        return True

    # ================= 钻石路线规划 =================
    # 在 (Bob位置, 钻石位置) 状态空间中做 Dijkstra，规则与 Mineur_v4.py 一致：
    # - Bob 不能进入地图外、岩石'1'、怪物格；进入土'2'会挖开；进水'3'需要氧气
    # - Bob 走进钻石格 = 推钻石；钻石不能进入岩石'1'、土'2'、怪物格
    # - 钻石要推进的土：先让 Bob 挖开（DIG_COST），挖不到的土记在 no_dig 里
    # allow_rock=True：能被炸弹炸到的岩石视为可通过（ROCK_COST）
    def water_steps(self, grille, plan):
        # 计划中 Bob 进水的次数（每次消耗 1 个氧气）
        return sum(1 for key, nb, nd, rock in plan if grille[nb[0]][nb[1]] == '3')

    def plan_with_air(self, grille, bob, diamant, exit_pos, state, monster_lst, **kw):
        # 规划路线，并保证进水次数不超过现有氧气；必要时用更高的进水代价重新规划
        for water_cost in (WATER_COST, 60):
            plan = self.plan_diamond(grille, bob, diamant, exit_pos, state, monster_lst,
                                     water_cost=water_cost, **kw)
            if plan is None:
                return None
            if self.water_steps(grille, plan) <= state['air']:
                return plan
        return None

    def plan_diamond(self, grille, bob, diamant, exit_pos, state, monster_lst,
                     block_monsters=True, allow_rock=False, water_cost=WATER_COST):

        ht, lg = len(grille), len(grille[0])
        goal = (exit_pos[0], exit_pos[1])
        monsters = {tuple(m['pos']) for m in monster_lst} if block_monsters else set()
        danger = self.danger_cells(monster_lst)
        region = self.monster_region(grille, monster_lst)

        def inside(l, c):
            return 0 <= l < ht and 0 <= c < lg

        def blastable(l, c):
            return bool(self.rock_bomb_spots(grille, (l, c), None, {}))

        start = (bob[0], bob[1], diamant[0], diamant[1])
        dist = {start: 0}
        parent = {start: None}
        heap = [(0, 0, start)]
        counter = 0

        while heap:
            cost, _, s = heapq.heappop(heap)
            if cost > dist[s]:
                continue
            bl, bc, dl, dc = s

            if (dl, dc) == goal:
                actions = []
                while parent[s] is not None:
                    prev, key, rock = parent[s]
                    actions.append((key, (s[0], s[1]), (s[2], s[3]), rock))
                    s = prev
                actions.reverse()
                return actions

            for dlig, dcol, key in DIRECTIONS:
                nl, nc = bl + dlig, bc + dcol
                if not inside(nl, nc) or (nl, nc) in monsters:
                    continue
                cell = grille[nl][nc]
                step = 1
                rock = None
                if cell == '1':
                    if not (allow_rock and blastable(nl, nc)):
                        continue
                    step += ROCK_COST
                    rock = (nl, nc)
                if cell == '3':
                    if state['air'] <= 0:
                        continue
                    step += water_cost
                if (nl, nc) in danger:
                    step += DANGER_COST
                if cell == '2' and any((nl + a, nc + b) in region for a, b, _ in DIRECTIONS):
                    step += OPEN_COST

                if (nl, nc) == (dl, dc):
                    # 推钻石
                    tl, tc = dl + dlig, dc + dcol
                    if not inside(tl, tc) or (tl, tc) in monsters:
                        continue
                    target = grille[tl][tc]
                    if target == '1':
                        if not (allow_rock and blastable(tl, tc)):
                            continue
                        step += ROCK_COST
                        rock = rock or (tl, tc)
                    elif target == '2':
                        if (tl, tc) in self.no_dig:
                            continue
                        step += DIG_COST
                    ns = (nl, nc, tl, tc)
                else:
                    ns = (nl, nc, dl, dc)

                new_cost = cost + step
                if ns not in dist or new_cost < dist[ns]:
                    dist[ns] = new_cost
                    parent[ns] = (s, key, rock)
                    counter += 1
                    heapq.heappush(heap, (new_cost, counter, ns))

        return None

    # ================= 炸弹任务 =================
    # 步骤：goto（走到放置点）→ 按 B 放炸弹 → retreat（离开 3x3 范围）
    #       → arm（时机合适时点击炸弹点燃）→ wait（等爆炸结束）

    def rock_bomb_spots(self, grille, rock, diamant, bomb_set_loc):
        # 3x3 范围能覆盖该岩石、且不碰到地图外圈的放置点
        spots = set()
        for i in [-1, 0, 1]:
            for j in [-1, 0, 1]:
                p = (rock[0] + i, rock[1] + j)
                if (self.zone_inside(grille, p) and grille[p[0]][p[1]] != '1'
                        and (diamant is None or p != (diamant[0], diamant[1]))
                        and p not in bomb_set_loc):
                    spots.add(p)
        return spots

    def start_rock_task(self, grille, bob, diamant, state, monster_lst, rock, bomb_set_loc):
        spots = self.rock_bomb_spots(grille, rock, diamant, bomb_set_loc)
        if not spots:
            return False
        if (bob[0], bob[1]) not in spots and \
                self.step_to(grille, bob, spots, diamant, state, monster_lst) is None:
            return False
        self.bomb_task = {'kind': 'rock', 'target': rock, 'spots': spots,
                          'pos': None, 'stage': 'goto', 'since': pygame.time.get_ticks()}
        self.set_phase("Phase 3: bomb needed to clear rock at " + str(rock))
        return True

    def predict_monster(self, monster, t):
        # 预测巡逻中（state 0）的怪物在时刻 t 的位置
        # 与 move_monster 一致：每次行动沿 move_routine 走一步，间隔约 MONSTER_ACTION
        routine = monster['move_routine']
        if monster['state'] != 0 or not routine:
            return None
        pos = tuple(monster['pos'])
        cursor = monster['move_cursor']
        next_time = monster['next_move_time']
        while next_time <= t:
            shift = routine[cursor % len(routine)]
            pos = (pos[0] + shift[0], pos[1] + shift[1])
            cursor += 1
            next_time += MONSTER_ACTION + 20   # 实际间隔略长于 500 毫秒（要等到下一帧）
        return pos

    def start_monster_task(self, grille, bob, diamant, state, monster_lst, bomb_set_loc):
        # 选一个附近的放置点：3x3 范围覆盖怪物巡逻路线上尽量多的格子
        targets = [m for m in self.alive(monster_lst) if m['state'] == 0 and m['move_routine']]
        if not targets:
            return False
        monster = min(targets, key=lambda m: self.monster_distance((bob[0], bob[1]), [m]))
        now = pygame.time.get_ticks()
        patrol = [self.predict_monster(monster, now + k * MONSTER_ACTION) for k in range(12)]
        # Bob 附近（4 步内）能到达的格子
        reach = {(bob[0], bob[1]): 0}
        queue = deque([(bob[0], bob[1])])
        monsters = {tuple(m['pos']) for m in monster_lst}
        while queue:
            cur = queue.popleft()
            if reach[cur] >= 4:
                continue
            for dl, dc, _ in DIRECTIONS:
                n = (cur[0] + dl, cur[1] + dc)
                if (n in reach or not (0 <= n[0] < len(grille) and 0 <= n[1] < len(grille[0]))
                        or grille[n[0]][n[1]] == '1' or n in monsters
                        or n == (diamant[0], diamant[1])
                        or (grille[n[0]][n[1]] == '3' and state['air'] <= 0)):
                    continue
                reach[n] = reach[cur] + 1
                queue.append(n)
        best, best_score = None, 0
        for p, steps in reach.items():
            if not self.zone_inside(grille, p) or p in bomb_set_loc or grille[p[0]][p[1]] == '3':
                continue
            if self.monster_distance(p, monster_lst) <= 1:
                continue
            zone = self.blast_zone(p)
            hits = sum(1 for q in patrol if q in zone)
            score = hits * 10 - steps
            if hits >= 2 and score > best_score:
                best, best_score = p, score
        if best is None:
            return False
        self.bomb_task = {'kind': 'monster', 'target': monster, 'spots': {best},
                          'pos': None, 'stage': 'goto', 'since': now}
        self.set_phase("Phase 3: monster blocks the route, setting a bomb trap at " + str(best))
        return True

    def ready_to_ignite(self, task, monster_lst, now):
        if task['kind'] == 'rock':
            return True
        monster = task['target']
        if monster not in monster_lst or monster['state'] == 3:
            return False
        zone = self.blast_zone(task['pos'])
        explode = now + BOMB_IGNITE
        # 爆炸前后 ±250 毫秒内，预测怪物都在爆炸范围内才点燃
        for dt in range(-250, 251, 50):
            p = self.predict_monster(monster, explode + dt)
            if p is None or p not in zone:
                return False
        return True

    def run_bomb_task(self, grille, bob, diamant, state, monster_lst, bomb_set_loc):
        # 返回 'acted'（做了动作）、'busy'（等待中）或 'done'（任务结束）
        task = self.bomb_task
        bob_pos = (bob[0], bob[1])
        now = pygame.time.get_ticks()

        if task['stage'] == 'goto':
            if bob_pos in task['spots']:
                task['pos'] = bob_pos
                task['stage'] = 'retreat'
                self.press(pygame.K_b)          # 按 B 放炸弹
                return 'acted'
            key = self.step_to(grille, bob, task['spots'], diamant, state, monster_lst)
            if key is None or now - task['since'] > 10000:
                self.bomb_task = None
                return 'done'
            self.press(key)
            return 'acted'

        if task['pos'] not in bomb_set_loc:
            # 炸弹已爆炸并消失（或没有放成功）
            self.bomb_task = None
            self.plan = []
            if task['kind'] == 'rock':
                print("[AI] Bomb exploded near rock", task['target'])
            else:
                print("[AI] Bomb exploded; monster health:", task['target']['health'])
            return 'done'

        zone = self.blast_zone(task['pos'])

        if task['stage'] == 'retreat':
            if bob_pos not in zone and self.monster_distance(bob_pos, monster_lst) > 1:
                task['stage'] = 'arm'
                task['since'] = now
                return 'busy'
            ht, lg = len(grille), len(grille[0])
            safe = {(l, c) for l in range(ht) for c in range(lg)
                    if (l, c) not in zone and self.monster_distance((l, c), monster_lst) > 1}
            key = self.step_to(grille, bob, safe, diamant, state, monster_lst)
            if key is None:
                return 'busy'
            self.press(key)
            return 'acted'

        if task['stage'] == 'arm':
            if bob_pos in zone:
                task['stage'] = 'retreat'
                return 'busy'
            # 等待时机（炸怪物最多等 20 秒，之后直接点燃）
            if self.ready_to_ignite(task, monster_lst, now) or now - task['since'] > 20000:
                self.click_cell(task['pos'])
                task['stage'] = 'wait'
            return 'busy'

        return 'busy'   # 'wait'：等待爆炸

    # ================= 自动控制 Bob =================
    def update(self, grille, bob, diamant, state,
               bomb_loc, oxygen_loc, monster_lst,
               exit=None, bomb_set_loc=None):

        current_time = pygame.time.get_ticks()
        if bomb_set_loc is None:
            bomb_set_loc = {}

        # 点燃时机每一帧都检查（点击不是移动，不受移动间隔限制）
        if self.bomb_task is not None and self.bomb_task['stage'] in ('arm', 'wait'):
            if self.run_bomb_task(grille, bob, diamant, state, monster_lst, bomb_set_loc) == 'busy':
                if not self.chased(bob, monster_lst):
                    return

        # 控制移动频率（被怪物追赶时反应更快）
        interval = FLEE_INTERVAL if self.chased(bob, monster_lst) else self.interval
        if current_time - self.last_action_time < interval:
            return

        if self.decide(grille, bob, diamant, state, bomb_loc, oxygen_loc,
                       monster_lst, exit, bomb_set_loc):
            self.last_action_time = current_time

    def decide(self, grille, bob, diamant, state, bomb_loc, oxygen_loc,
               monster_lst, exit, bomb_set_loc):

        bob_pos = (bob[0], bob[1])
        dia_pos = (diamant[0], diamant[1])
        self.grille, self.state = grille, state

        # ----- 钻石已在出口（主循环会宣布胜利）
        if exit is not None and dia_pos == (exit[0], exit[1]):
            self.set_phase("Phase 4: diamond reached the exit")
            return False

        # ----- 被怪物追赶：先躲开
        if self.chased(bob, monster_lst):
            if self.flee(grille, bob, diamant, state, monster_lst):
                self.plan = []
                return True

        # ----- 进行中的炸弹任务
        if self.bomb_task is not None:
            result = self.run_bomb_task(grille, bob, diamant, state, monster_lst, bomb_set_loc)
            if result == 'acted':
                return True
            if result == 'busy':
                return False

        # ----- 有炸弹正在燃烧/爆炸：在范围内就撤离，否则原地等待
        lit = [p for p, (bstate, _) in bomb_set_loc.items() if bstate in (1, 2)]
        if lit:
            zone = set()
            for p in lit:
                zone |= self.blast_zone(p)
            if bob_pos in zone:
                ht, lg = len(grille), len(grille[0])
                safe = {(l, c) for l in range(ht) for c in range(lg) if (l, c) not in zone}
                key = self.step_to(grille, bob, safe, diamant, state, monster_lst)
                if key is not None:
                    self.press(key)
                    return True
            return False

        # ----- 被怪物挡路太久：用炸弹对付怪物（第三阶段）
        now = pygame.time.get_ticks()
        if (self.blocked_since is not None and now - self.blocked_since > BLOCKED_LIMIT
                and state['bomb'] > 0):
            if self.start_monster_task(grille, bob, diamant, state, monster_lst, bomb_set_loc):
                self.blocked_since = None
                return self.run_bomb_task(grille, bob, diamant, state,
                                          monster_lst, bomb_set_loc) == 'acted'

        # ----- 第一阶段：收集道具
        targets = set(bomb_loc) | set(oxygen_loc)
        if targets:
            key = self.step_to(grille, bob, targets, diamant, state, monster_lst)
            if key is not None:
                self.set_phase("Phase 1: collecting resources")
                return self.move(key, bob, monster_lst)

        if exit is None:
            return False

        # ----- 第二阶段：规划钻石路线（沿用计划，偏离时重新规划）
        monster_cells = {tuple(m['pos']) for m in monster_lst}
        if self.plan:
            key, nb, nd, rock = self.plan[0]
            if nb in monster_cells or nd in monster_cells or grille[nb[0]][nb[1]] == '1':
                self.plan = []
        if not self.plan or self.plan_start != (bob_pos, dia_pos):
            self.plan = self.plan_with_air(grille, bob, diamant, exit, state, monster_lst) or []
            if not self.plan:
                # 怪物可能只是暂时挡路：不把怪物当墙再规划一次
                self.plan = self.plan_with_air(grille, bob, diamant, exit, state, monster_lst,
                                               block_monsters=False) or []
            if not self.plan:
                # ----- 第三阶段：地形挡路，用炸弹炸开岩石
                if state['bomb'] > 0:
                    rock_plan = self.plan_with_air(grille, bob, diamant, exit, state, monster_lst,
                                                   block_monsters=False, allow_rock=True)
                    if rock_plan:
                        rock = next(a[3] for a in rock_plan if a[3] is not None)
                        if self.start_rock_task(grille, bob, diamant, state, monster_lst,
                                                rock, bomb_set_loc):
                            return self.run_bomb_task(grille, bob, diamant, state,
                                                      monster_lst, bomb_set_loc) == 'acted'
                self.set_phase("No route to the exit: blocked by rock, soil, water or monsters")
                return False
            self.plan_start = (bob_pos, dia_pos)
            if self.phase != "Phase 2: pushing the diamond towards the exit":
                self.set_phase("Phase 2: pushing the diamond towards the exit")
                print("[AI] route planned:", len(self.plan), "moves")

        # 正在去挖的土：挖开之前不换目标
        if self.dig_target is not None:
            t = self.dig_target
            if grille[t[0]][t[1]] != '2':
                self.dig_target = None      # 已经挖开：重新规划
                self.plan = []
                return False
            dig_key = self.step_to(grille, bob, {t}, diamant, state, monster_lst)
            if dig_key is None:
                if self.step_to(grille, bob, {t}, diamant, state, monster_lst,
                                block_monsters=False) is None:
                    self.no_dig.add(t)      # 即使没有怪物也挖不到：以后避开
                    self.dig_target = None
                    self.plan = []
                    return False
                # 怪物挡住了唯一的通道：等待（超过 BLOCKED_LIMIT 会尝试用炸弹对付怪物）
                if self.blocked_since is None:
                    self.blocked_since = pygame.time.get_ticks()
                self.set_phase("Waiting: the monster blocks the only way to the soil at " + str(t))
                return False
            return self.move(dig_key, bob, monster_lst)

        # 计划中的第一次推钻石：如果钻石要进入的格子还是土，先去挖开
        for key, nb, nd, rock in self.plan:
            if nd != dia_pos:
                if grille[nd[0]][nd[1]] == '2':
                    self.dig_target = nd      # 记住目标，下一步开始去挖
                    return self.decide(grille, bob, diamant, state, bomb_loc, oxygen_loc,
                                       monster_lst, exit, bomb_set_loc)
                break

        # ----- 执行计划的下一步（推钻石 = 第四阶段：推向出口）
        key, nb, nd, rock = self.plan[0]
        if not self.move(key, bob, monster_lst):
            return False
        self.plan.pop(0)
        self.plan_start = (nb, nd)
        return True
