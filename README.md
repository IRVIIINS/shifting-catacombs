# The Shifting Catacombs

A first-person maze you escape while ember wraiths hunt you. Built in Python with OpenGL and custom GLSL shaders.

Final project for COSC 4370 Computer Graphics, University of Houston, Fall 2026.

![An ember wraith ahead in a torch-lit corridor](docs/maze_wraith.png)

| The goal portal | The maze from above |
|---|---|
| ![Goal portal](docs/maze_goal.png) | ![Top view](docs/maze_above.png) |

## Run it

```bash
python3 -m pip install -r requirements.txt
python3 COSC_4370_Final_Maze.py
```

The game looks for textures in `textures/`. Music is optional: put `Element.mp3` and `Abnormal_Circumstances.mp3` next to the script to hear it. The tracks aren't included here.

## Controls

| Key | Action |
|---|---|
| W A S D, mouse | move, look |
| Shift / Space | sprint / jump |
| E | use a lucky block |
| F | spend a compass hint, which lights the way out |
| M / H / C | minimap / HUD / ceiling |
| + / - / 0 | volume up / down / mute |
| R / N | restart this maze / new maze |
| Tab / Esc | free the mouse / quit |

## What was done

- **Maze generation.** A 36 x 36 grid carved from a random seed, then braided: some dead ends are opened so there are loops to escape through.
- **Pathfinding.** The solver finds the shortest route out. Each wraith runs a breadth-first search over the cells to chase you.
- **Lighting.** Blinn-Phong in a fragment shader with up to 8 nearby lights, distance fog, and ambient occlusion baked into the vertices.
- **Sprites.** Torches, items and wraiths are camera-facing billboards blended after the walls.
- **Gameplay.** Traps, boost pads, lava, webs, lucky blocks, hearts, a compass and a minimap.
- **Performance.** Static walls are compiled into display lists, so Python doesn't resend about 21,000 quads each frame.

## How it's organized

| Part | Job |
|---|---|
| `Shader` | compiles GLSL and sets uniforms |
| `Maze` | carving, braiding, solving, placing items |
| `build_display_lists` | turns the maze into geometry |
| `Wraith` | one enemy's state |
| `Game` | input, physics, updates, drawing, HUD |

## What I'd do next

- Replace display lists with VBOs and a modern `#version 330` pipeline.
- Use A* instead of BFS for larger mazes.
- Add shadow maps for the torches.
