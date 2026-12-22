
# Bob le Mineur

A grid-based adventure game developed with **Python** and **Pygame**.

In **Bob le Mineur**, the player explores underground maps, collects resources, moves a diamond to the exit, avoids monsters, and uses bombs to overcome obstacles.

The game provides two ways to play:

- **Human Player Mode** — control Bob manually using the keyboard and mouse.
- **AI Controller Mode** — play the game using the AI controller.

---

## 1. Game Overview

The game takes place on a grid-based underground map.

The player controls Bob and must navigate through different types of terrain, interact with objects, collect resources, and reach the exit with the diamond.

### Main Game Elements

| Element | Description |
|---|---|
| Bob | The player-controlled character. |
| Diamond | The objective that must be moved to the exit. |
| Exit | The destination for completing the game. |
| Monsters | Enemies that move around the map and can attack Bob. |
| Bombs | Explosive objects used to clear surrounding obstacles and damage monsters. |
| Oxygen | A resource consumed when Bob moves through water. |

### Gameplay Preview

![Game Interface](docs/captures/game-interface.png)

[Watch Game Overview](https://github.com/adawangfr-pixel/python-BobLeMineur/blob/main/docs/videos/Game%20Overview.mp4)

---

## 2. Game Environment

The underground map is composed of a grid of cells.

### Terrain Types

| Terrain | Description |
|---|---|
| Tunnel | An accessible area where Bob can move freely. |
| Rock | An obstacle that blocks movement. |
| Soil | Diggable terrain that Bob can remove by moving through it. |
| Water | A special terrain that consumes oxygen when Bob enters it. |

The map also contains interactive objects such as bombs, oxygen pickups, monsters, the diamond, and the exit.

---

## 3. Player Status and Resources

The status bar displays Bob's current health and available resources.

| Resource | Description |
|---|---|
| Health | Represents Bob's remaining health. |
| Bombs | Indicates the number of bombs available for placement. |
| Oxygen | Indicates the remaining oxygen supply. |

Resources can change during gameplay:

- Bob loses health when attacked by monsters or affected by explosions.
- Bob can collect additional bombs.
- Bob can collect oxygen supplies.
- Moving through water consumes oxygen.

### Gameplay Screenshot

![Player Status](docs/captures/game-interface.png)

### Gameplay Demonstration

[Watch Player Status and Resources](https://github.com/adawangfr-pixel/python-BobLeMineur/blob/main/docs/videos/Player%20Status%20and%20Resources.mp4)

---

## 4. Core Game Mechanics

### 4.1 Movement and Digging

Bob moves one cell at a time using the arrow keys.

- Arrow keys control movement in four directions.
- Rock blocks Bob's movement.
- Soil can be dug through by moving into it.
- Monsters block movement.
- Water can be crossed at the cost of oxygen.

When Bob moves through soil, the corresponding cell becomes a tunnel.

### Gameplay Screenshot

![Game Interface](docs/captures/game-interface.png)

### Gameplay Demonstration

[Watch Movement and Digging](https://github.com/adawangfr-pixel/python-BobLeMineur/blob/main/docs/videos/Movement%20and%20Digging.mp4)

### 4.2 Diamond Movement

The diamond is the main objective of the game.

Bob can push the diamond in the direction of movement.

The diamond cannot be pushed into cells occupied by obstacles such as rock, soil, or monsters.

The player must find a suitable path to move the diamond towards the exit.

### Gameplay Screenshot

![Diamond Movement](docs/captures/diamond-movement.png)

### Gameplay Demonstration

[Watch Diamond Movement](https://github.com/adawangfr-pixel/python-BobLeMineur/blob/main/docs/videos/Diamond%20Movement.mp4)

### 4.3 Bomb System

Bob can place bombs on the current cell.

- Press `B` to place a bomb.
- Click on a placed bomb with the left mouse button to ignite it.
- The bomb explodes after a countdown.
- The explosion affects a 3 × 3 area around the bomb.
- Non-water cells in the affected area are cleared.
- Bob and monsters within the explosion area can take damage.

Each bomb explosion causes 40 points of damage.

### Gameplay Screenshot

![Bomb System](docs/captures/bomb-system.png)

### Gameplay Demonstration

[Watch Bomb System](https://github.com/adawangfr-pixel/python-BobLeMineur/blob/main/docs/videos/Bomb%20System.mp4)

### 4.4 Monster Behaviour

Monsters move around the underground map.

Their behaviour includes:

- **Patrolling:** Monsters follow a generated movement route.
- **Detection:** Monsters can detect Bob when he is close enough and has a clear line of sight.
- **Chasing:** Monsters can move towards Bob.
- **Attacking:** Monsters can damage Bob when they are close enough.
- **Damage:** Bomb explosions can damage monsters.

A monster attack causes 20 points of damage to Bob.

### Gameplay Screenshot

![Monster Behaviour](docs/captures/monster-behaviour.png)

### Gameplay Demonstration

[Watch Monster Behaviour](https://github.com/adawangfr-pixel/python-BobLeMineur/blob/main/docs/videos/Monster%20Behaviour.mp4)

### 4.5 Water and Oxygen

Water is a special terrain type.

When Bob enters a water cell, his oxygen supply decreases.

Oxygen pickups can be collected to restore the available oxygen supply.

If Bob runs out of oxygen while moving through water, the game ends.

### Gameplay Screenshot

![Water and Oxygen](docs/captures/water-oxygen.png)

### Gameplay Demonstration

[Watch Water and Oxygen](https://github.com/adawangfr-pixel/python-BobLeMineur/blob/main/docs/videos/Water%20and%20Oxygen.mp4)

---

## 5. Game Modes

The game supports two modes.

### Human Player Mode

The player controls Bob directly through keyboard and mouse inputs.

### AI Controller Mode

The game can also be played using the AI Controller mode.

Both modes use the same game environment, map, objects, and gameplay rules.

---

## 6. Controls

| Input | Action |
|---|---|
| `↑` | Move up |
| `↓` | Move down |
| `←` | Move left |
| `→` | Move right |
| `B` | Place a bomb |
| Left mouse click on a bomb | Ignite the bomb |
| `ESC` | Quit the game |

At startup, select a game mode in the console:

- Enter `1` for Human Player Mode.
- Enter `2` for AI Controller Mode.

---

## 7. Game Rules and End Conditions

### Victory

The player wins when the diamond reaches the exit.

### Defeat

The game ends when Bob's health reaches zero or when he runs out of oxygen while moving through water.

---

## 8. Technical Implementation

The game is implemented in Python using Pygame.

The main program is organized around several functions:

| Function | Responsibility |
|---|---|
| `chargement_jeu()` | Loads and initializes the map and game objects. |
| `visualise_state()` | Displays the player's health and resources. |
| `visualise_jeu()` | Renders the game map, characters, and objects. |
| `position()` | Converts mouse coordinates into grid coordinates. |
| `checkBomb()` | Manages bomb countdowns and explosions. |
| `bresenham_line()` | Calculates a grid-based line between two positions. |
| `line_of_sight()` | Checks visibility between two positions. |
| `accessible()` | Checks whether a grid cell is accessible. |
| `distance()` | Calculates Manhattan distance. |
| `monster_detect()` | Handles monster detection and behaviour states. |
| `monster_routine()` | Generates monster patrol routes. |
| `move_monster()` | Updates monster movement and attacks. |

---

## 9. Installation and Execution

### Requirements

- Python 3
- Pygame

Install Pygame:

```bash
pip install pygame
```

### Run the Game

Clone the repository:

```bash
git clone https://github.com/adawangfr-pixel/python-BobLeMineur.git
```

Navigate to the project directory:

```bash
cd python-BobLeMineur
```

Run the main program:

```bash
python Mineur_v4.py
```

At startup, select the desired game mode in the console.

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
│   └── ...
│
└── docs/
    ├── captures/
    │   ├── game-interface.png
    │   ├── diamond-movement.png
    │   ├── bomb-system.png
    │   ├── monster-behaviour.png
    │   └── water-oxygen.png
    │
    └── videos/
        ├── Game Overview.mp4
        ├── Player Status and Resources.mp4
        ├── Movement and Digging.mp4
        ├── Diamond Movement.mp4
        ├── Bomb System.mp4
        ├── Monster Behaviour.mp4
        └── Water and Oxygen.mp4
```

---

## 11. Map Configuration

The map is loaded from `grille.txt`.

The file defines the number of rows and columns, followed by the grid content.

| Symbol | Meaning |
|---|---|
| `0` | Tunnel |
| `1` | Rock |
| `2` | Soil |
| `3` | Water |
| `B` | Bob's initial position |
| `D` | Diamond |
| `E` | Exit |
| `P` | Bomb pickup |
| `X` | Oxygen pickup |
| `M` | Monster |

---

## 12. Project Information

**Project:** Bob le Mineur  
**Language:** Python  
**Game Library:** Pygame  
**Main File:** `Mineur_v4.py`

Developed as a Python game development project.

**GitHub Repository:**

https://github.com/adawangfr-pixel/python-BobLeMineur
