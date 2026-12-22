
# Bob Le Mineur

A 2D grid-based mining adventure game developed in Python using Pygame. Players control Bob, an underground miner, who must navigate through obstacles, collect resources, avoid monsters, use bombs strategically, and push a diamond to the exit.

The game features two playable modes: **Human Player Mode** and **AI Controller Mode**.

---

## 1. Game Overview

The game takes place on a two-dimensional underground grid composed of tunnels, rocks, soil, and water.

The player's objective is to guide Bob through the map, manage available resources, overcome obstacles and monster encounters, and finally push the diamond to the exit.

### Main Objectives

- Navigate through the underground map.
- Dig through soil to create accessible paths.
- Collect bombs and oxygen supplies.
- Avoid or fight monsters.
- Manage health and oxygen resources.
- Push the diamond to the exit to complete the game.

![Game Interface](docs/images/game-interface.png)

---

## 2. Game Environment

The game map is represented by a two-dimensional grid. Each cell represents a different terrain type or game element.

### Terrain Types

| Element | Description | Game Behavior |
|---|---|---|
| Tunnel | Empty passage | Bob can move through it. |
| Rock | Solid obstacle | Blocks Bob's movement. |
| Soil | Diggable terrain | Turns into a tunnel when Bob enters it. |
| Water | Water area | Requires oxygen when Bob enters. |

### Game Objects

| Object | Description |
|---|---|
| Bob | The player-controlled miner. |
| Diamond | The main objective that must be pushed to the exit. |
| Exit | The destination of the diamond. |
| Monster | An enemy that patrols the map and can chase and attack Bob. |
| Bomb | An explosive item used to clear obstacles and damage nearby entities. |
| Oxygen | A resource that restores Bob's oxygen supply. |

![Game Map](docs/images/game-map.png)

---

## 3. Player Status and Resources

The game displays Bob's current status in a dedicated status bar.

| Status | Initial Value | Description |
|---|---:|---|
| Health | 100 HP | Decreases when Bob is damaged. |
| Bombs | 3 | Available bombs for clearing obstacles and attacking monsters. |
| Oxygen | 6 | Oxygen units available for entering water. |

### Health

Bob starts with 100 health points.

- Bomb explosions can cause 40 damage.
- Monster attacks cause 20 damage.
- The game ends when health reaches zero or below.

### Bombs

Bombs can be collected throughout the map. Each collected bomb increases the available bomb count by one.

### Oxygen

Oxygen is consumed when Bob enters a water cell.

- Entering a water cell consumes one oxygen unit.
- Collecting an oxygen item restores three units.
- Running out of oxygen while entering water results in drowning.

![Player Status](docs/images/player-status.png)

---

## 4. Core Game Mechanics

### 4.1 Player Movement and Digging

Bob moves one grid cell at a time using the arrow keys.

- Tunnels are accessible.
- Rocks block movement.
- Soil is automatically removed when Bob enters the cell.
- Water requires sufficient oxygen.

![Movement and Digging](docs/images/movement-digging.png)

### 4.2 Diamond Movement

The diamond is the main objective of the game.

Bob can push the diamond by moving into its cell. The diamond moves one cell in the same direction.

The diamond cannot be pushed into:

- Rocks.
- Soil.
- Cells occupied by monsters.

The player must plan the movement of the diamond carefully to reach the exit.

![Diamond Movement](docs/images/diamond-movement.png)

### 4.3 Bomb System

The bomb system consists of three stages:

1. **Placement:** Bob places a bomb on his current position.
2. **Ignition:** The player clicks on the placed bomb to activate it.
3. **Explosion:** After a two-second countdown, the bomb explodes.

The explosion affects a 3 × 3 area centered on the bomb.

- Non-water terrain cells within the blast area are cleared into tunnels.
- Bob can take damage if caught in the blast.
- Monsters within the blast area also take damage.
- The explosion effect remains visible for approximately one second.

![Bomb Placement](docs/images/bomb-placement.png)

![Bomb Explosion](docs/images/bomb-explosion.png)

### 4.4 Monster Behavior

Monsters have several states:

| State | Description |
|---|---|
| Standby | Follows a predefined patrol route. |
| Chasing | Detects Bob and moves towards him when visibility conditions are met. |
| Attack | Attacks Bob when close enough. |
| Dead | Removed from the game after being defeated. |

Monster detection considers distance and line of sight.

Rocks and soil can block the monster's line of sight. When Bob is detected within the defined detection range, the monster can switch from patrol to chasing behavior.

Bomb explosions can damage monsters.

![Monster Patrol](docs/images/monster-patrol.png)

![Monster Encounter](docs/images/monster-encounter.png)

### 4.5 Water and Oxygen Management

Water cells introduce an additional movement constraint.

Bob must manage oxygen carefully before entering water. Oxygen supplies can be collected from the map to restore his available oxygen.

![Water and Oxygen](docs/images/water-oxygen.png)

---

## 5. Game Modes

The game provides two modes, selected when the program starts.

### Human Player Mode

The player controls Bob manually using the keyboard and mouse.

![Human Player Mode](docs/images/human-mode.png)

[Watch Human Player Mode Demo](docs/videos/human-mode.mp4)

### AI Controller Mode

The game runs with an automatic controller that operates Bob.

Both modes use the same game environment and game rules.

![AI Controller Mode](docs/images/ai-mode.png)

[Watch AI Controller Mode Demo](docs/videos/ai-mode.mp4)

---

## 6. Controls

| Input | Action |
|---|---|
| ↑ Up Arrow | Move Bob upward |
| ↓ Down Arrow | Move Bob downward |
| ← Left Arrow | Move Bob left |
| → Right Arrow | Move Bob right |
| B | Place a bomb |
| Left Mouse Click | Ignite a placed bomb |
| ESC | Quit the game |

**Note:** The game window must have keyboard focus to receive keyboard input. If the arrow keys do not respond, click inside the game window once.

---

## 7. Game Rules and End Conditions

### Victory

The player wins when the diamond reaches the exit.

The game displays:

```text
Bravo ! Vous avez gagné !
```

### Defeat

The game ends when:

- Bob's health reaches zero or below.
- Bob enters water without sufficient oxygen.

---

## 8. Technical Implementation

### Technologies

- **Programming Language:** Python
- **Game Framework:** Pygame
- **Graphics:** Pygame image loading and rendering
- **Game Map:** Text-based grid configuration
- **Game Timing:** Pygame Clock and game tick management

### Main Program Functions

The following functions are implemented in `Mineur_v4.py`.

| Function | Responsibility |
|---|---|
| `chargement_jeu()` | Loads the map and initializes game objects. |
| `visualise_state()` | Displays health, bombs, and oxygen. |
| `visualise_jeu()` | Renders the map, player, diamond, monsters, and objects. |
| `flashing_alpha()` | Creates the bomb flashing effect. |
| `position()` | Converts mouse pixel coordinates into grid coordinates. |
| `checkBomb()` | Updates bomb states and handles explosions. |
| `bresenham_line()` | Calculates grid cells along a straight line. |
| `line_of_sight()` | Checks visibility between two positions. |
| `accessible()` | Checks whether a grid cell is accessible. |
| `distance()` | Calculates Manhattan distance between two positions. |
| `dans_grille()` | Checks whether a position is inside the map. |
| `monster_detect()` | Handles monster detection and behavior changes. |
| `monster_blockage()` | Checks whether a monster occupies a given cell. |
| `monster_routine()` | Generates monster patrol routes. |
| `move_monster()` | Updates monster movement and timing. |

---

## 9. Installation and Execution

### Requirements

- Python 3
- Pygame
- Project resource files and map configuration

### Install Pygame

```bash
pip install pygame
```

### Run the Game

Open a terminal in the project directory and execute:

```bash
python Mineur_v4.py
```

Select a game mode when prompted:

```text
========== BOB LE MINEUR ==========
1. Human Player
2. AI Controller

Choose game mode (1/2):
```

Enter `1` for Human Player Mode or `2` for AI Controller Mode.

**Note:** The main program imports `DemoController` from `demo_controller.py`. This companion file must be present even when selecting Human Player Mode.

---

## 10. Project Structure

```text
python-BobLeMineur/
│
├── Mineur_v4.py
├── demo_controller.py
├── grille.txt
│
├── ico/
│   ├── background.png
│   ├── mineur.png
│   ├── diamant.png
│   ├── cave-exit.png
│   ├── bomb.png
│   ├── bomb-explode.png
│   ├── bang-64.png
│   ├── oxygen.png
│   ├── bubbles.png
│   ├── monster_standby.png
│   ├── monster_attack.png
│   └── monster_dead.png
│
├── docs/
│   ├── images/
│   └── videos/
│
└── README.md
```

### Map Configuration

The map is loaded from `grille.txt`.

The first two lines define the number of rows and columns. The remaining lines contain semicolon-separated cell values.

| Symbol | Meaning |
|---|---|
| `0` | Tunnel |
| `1` | Rock |
| `2` | Soil |
| `3` | Water |
| `B` | Bob's starting position |
| `D` | Diamond |
| `E` | Exit |
| `P` | Bomb pickup |
| `X` | Oxygen pickup |
| `M` | Monster |

---

## 11. Gameplay Demonstration

The following section can be completed with screenshots and video recordings of the actual game.

| Feature | Screenshot | Video |
|---|---|---|
| Game Interface | `game-interface.png` | `game-overview.mp4` |
| Player Movement | `movement-digging.png` | `movement.mp4` |
| Diamond Movement | `diamond-movement.png` | `diamond.mp4` |
| Bomb System | `bomb-explosion.png` | `bomb.mp4` |
| Monster Behavior | `monster-encounter.png` | `monster.mp4` |
| Water and Oxygen | `water-oxygen.png` | `water-oxygen.mp4` |
| Human Mode | `human-mode.png` | `human-mode.mp4` |
| AI Mode | `ai-mode.png` | `ai-mode.mp4` |

---

## 12. Project Information

**Project:** Bob Le Mineur  
**Framework:** Python / Pygame  
**Author:** Ada Wang
