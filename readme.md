![QuantaVania](https://github.com/devilkiller-ag/QuantaVania/assets/43639341/ce51cd4b-bc14-45ee-bacd-b6d6d202548e)
<p align="center"><b>“Bridging the gap between quantum computation industry need and students in the field of quantum computing by means of an interactive quantum sandbox game.”</b></p>

<hr />
<p align="center"><b>Team Name: </b>SilentRaiders</p>
<p align="center"><b>Team Members: </b> <a href="https://www.linkedin.com/in/aniket-das-06829b141/" target="_blank">Aniket Das</a>, <a href="https://ashmitjsg.vercel.app/" target="_blank">Ashmit JaiSarita Gupta</a></p>
<hr />

<!-- ------------------------------------------------------------------------- -->

<h1>QuantaVania</h1>

[![Play on itch.io](https://img.shields.io/badge/▶_Play_in_browser-itch.io-fa5c5c?style=for-the-badge)](https://ashmitjsg.itch.io/quantavania)
&nbsp;[![Watch the demo](https://img.shields.io/badge/▶_Watch_demo-YouTube-ff0000?style=for-the-badge)](https://youtu.be/hiG8MVEmIc8)
&nbsp;[![qcge on PyPI](https://img.shields.io/pypi/v/qcge?label=qcge&style=for-the-badge)](https://pypi.org/project/qcge/)

<p>
 QuantaVania is an action-adventure 2D platformer game with the potential to evolve into an open-world sandbox game in which players can learn quantum computing from the ground up while playing, design their own game level, and share it with others in the quantum community via our web platform, and mine qubits, quantum gates and power-ups. 
</p>

<p>
 Our game will not only allow them to run the game on their local device but also on real quantum computers and simulators from various quantum computing providers like IBM Quantum, IONQ, Rigetti Computing, etc.
</p>

<p>
We intend to teach the players quantum computing as they go through the levels. We'll expose them to qubits in the first level, and then they'll have to find the X-Gate hiding behind any box or monster. As the levels progress, the player will discover new gates that he may use in the gun circuit. And, at the end of each level, we will introduce to the user each quantum algorithm, from basic to advanced, in the form of a game problem.
</p>

<!-- ------------------------------------------------------------------------- -->

<h2>Game Story</h2>
<p>
It is the year 2070, Quantum Computers are now mainstream. You are a Quantum software developer working on a VR game that fully immerses the user in a Quantum Computer game. While testing the game, you discover that you are unable to log out, the game glitches and you find yourself falling endlessly into an abyss, where your virtual avatar is stripped of its layers as it descends down the Dark Abyss with a faint greenish glow, and that you have become a small glowing cube of bits and qubits with the only thing left is your memory and soul encrypted in it.
</p>

<p>
But, determined to escape this perilous condition, you go into the neon dungeons, defeating the bots and collecting your avatar's lost data and quantum gates as you go. With each level you pass, you get one step closer to the actual world re-gaining your human avatar.
</p>

- Defeat enemies to collect qubits and quantum gates. Qubits are important for regaining health, and shield status, and defeating the enemies of the quantum world, quantum gates are required to upgrade weapons or solve challenges at each level.
- Every enemy has different states, configure the quantum circuit inside you (with the gates you collect) to match the enemy state and damage them.
- As you move towards a higher level, you have to solve interesting challenges based on quantum computing principles and algorithms.

Watch Gameplay on YouTube: https://youtu.be/hiG8MVEmIc8

<!-- ------------------------------------------------------------------------- -->

<h2>How to Play</h2>

<h3>Overworld (level select)</h3>

- **← / →** - slide the cursor between level nodes (you can glide past locked nodes to reach your custom levels).
- **Enter / Space** - enter the selected level (locked story levels won't open).
- **Q** - open the TSP / QUBO challenge.
- **B** (or click **+ BUILD**) - open the level builder.

Story levels (LEVEL 1–5) unlock in order as you clear them. Player-made levels (shown as **LEVEL X**) are always playable.

<h3>In a level</h3>

**Move & survive**
- **← / →** - move the player. **Spacebar** - jump.
- **Esc** - leave the level, back to the overworld.

**Build the quantum circuit** (grid, top-left)
- **W, A, S, D** - move the circuit cursor.
- **X / Y / Z / H** - place that gate. **Backspace** - remove gate. **Delete** - clear the circuit.
- **C**, then **R / F** - make a gate controlled (CX/CY/CZ/CH), placing the control above/below.
- **Q / E** - turn X/Y/Z into RX/RY/RZ; Q rotates −π/8, E rotates +π/8.

**Fight with your qubit state**
- **M** *(or left-click)* - measure the circuit and store the result as your state.
- **N** *(or right-click)* - fire a qubit bullet carrying the measured state.
- Each enemy shows its own state (e.g. `|11⟩`). A bullet **damages** an enemy only when its bits don't overlap the enemy's (dot-product = 0) - e.g. fire **|00⟩** at a **|11⟩** enemy. Matching states *heal* it. Build the circuit so the measurement gives the right counter-state.
- Note: the crab-with-cannon is a **ShootMonster** (it shoots when you're within range); the green cube is the enemy state you must beat.

<h3>TSP / QUBO challenge (press Q)</h3>

A Travelling-Salesman puzzle solved as a QUBO by simulated annealing.
- **↑ / ↓** - increase / decrease **R** (the constraint penalty weight). Mouse: the on-screen ▲/▼ buttons.
- **Enter / Space** (or **Solve**) - run the annealer at the current R.
- **Esc** (or **GO BACK**) - return to the overworld.
- Read-out: **Energy** = tour length (lower = better), **Pf** = fraction of valid tours (1.00 = all legal). Goal: tune **R** so **Pf = 1.00** with the lowest **Energy** - that's the shortest valid loop. Too-low R → broken tours; too-high R → feasible but not optimal.

<h3>Level builder (press B)</h3>

- **← / →** - cycle the tile/object to place. Click the menu (bottom-right) to pick a category.
- **Left-drag** - paint tiles; **middle-drag** - pan the canvas; **right-drag** - erase.
- **Left-click PLAY** (top-left) - playtest the current map immediately (not saved).
- **Left-click SAVE** (top-right) - save as a **new** level (next free slot, never overwrites) and return to the overworld, where it appears as a new node.

<!-- ------------------------------------------------------------------------- -->
<h2>Tech stack & runtimes</h2>

QuantaVania now runs on **two targets from one codebase** - desktop and the browser
(itch.io) - using the [**qcge** (Quantum Circuit Game Engine)](https://pypi.org/project/qcge/)
that was extracted from this game and Quantum-Breakout.

Each quantum subsystem has a **dual backend** that auto-selects:

| Subsystem | Desktop | Browser (pygbag/WebAssembly) |
|-----------|---------|------------------------------|
| In-level circuit grid (qcge) | real **Qiskit 2.x** statevector | qcge **pure-Python** simulator |
| TSP / QUBO challenge | **D-Wave** annealing (`pyqubo`+`neal`, or a real QPU with a token) | **pure-Python** simulated annealer |

Qiskit and the D-Wave stack can't run under Pyodide, so the browser build falls back
to dependency-free pure-Python implementations (and stays numpy-free, which pygbag
requires). See [WEB_BUILD.md](WEB_BUILD.md).

<h2>Installation Instruction</h2>
To download and play QuantaVania, follow these steps:

<h3>Quick Instruction (desktop)</h3>

Run from the **repository root** (assets resolve relative to the working directory):

```bash
git clone https://github.com/your-username/your-repo.git
cd QuantaVania
pip install -r requirements.txt    # or:  uv venv && uv pip install -r requirements.txt
python code/main.py                # or:  uv run python code/main.py
```

Run from the repo root (assets resolve relative to the working directory). Controls are in **How to Play** above.

<h3>Browser build (itch.io)</h3>

```bash
pip install -r requirements-dev.txt   # adds pygbag (or: uv pip install -r requirements-dev.txt)
bash build_web.sh                     # -> web-build/build/web/  (themed, qcge vendored)
python make_itch_zip.py               # -> quantavania-itch.zip (index.html at the root)
```

Upload `quantavania-itch.zip` to itch.io as an **HTML** project, tick *"played in the browser"*, set the viewport to **1280×720**.

**Local preview:** a plain `python -m http.server` will **not** work (no CDN proxy / cross-origin-isolation headers → blank screen). Use pygbag's dev server, then re-apply the theme it strips on each rebuild and hard-refresh:

```bash
cd web-build && python -m pygbag --port 8000 main.py     # open http://localhost:8000
# in another terminal, to restore the theme:
bash patch_index.sh web-build/build/web/index.html
```

See [WEB_BUILD.md](WEB_BUILD.md) for the full browser pipeline and the WASM constraints.

<h3>Detailed Instruction</h3>

1. Clone the repository to your local machine:

   ```bash
   git clone https://github.com/your-username/your-repo.git
   ```
2. Navigate to the game directory:

   ```bash
   cd QuantaVania
   ```
3. Create a virtual environment (optional but recommended):
    ```bash
    python -m venv qvenv
    ```
4. Activate the virtual environment:
    - On Windows:
      ```bash
      qvenv\Scripts\activate
      ```
    - On macOS and Linux:
      ```bash
      source qvenv/bin/activate
      ```
5. Install dependencies:
     ```bash
     pip install -r requirements.txt
     ```
6. Run the game from the repository root:
   ```bash
   python code/main.py
   ```
7. The QUBO / TSP challenge is reachable in-game - press **Q** in the overworld
   (no separate script). To run it standalone for testing: `cd code && python -m quantum.qubo_minigame`.
<!-- ------------------------------------------------------------------------- -->
<hr />

<h1>Problem we are trying to solve</h1>

<p align="center"><b>“The gap between quantum computation industry needs and students in the field of quantum computing.”</b></p>

<p>
The gap between the quantum computation industry's needs and students in the field of quantum computing is significant. According to McKinsey & Company, there is only one qualified quantum candidate available for every three quantum job openings. By 2025, they predict that less than 50 percent of quantum computing jobs will be filled unless significant interventions occur.
</p>

<p>
There are a number of factors contributing to this gap. One of the main factors is that students find it difficult to get started in this field due to a lack of educational resources focusing on audiences with no experience. Usually, undergraduate students with no experience in reading documentation and research papers find it difficult to understand the concepts of quantum computing through them.
</p>

<p>
The quantum computing industry is growing rapidly, and there is a strong demand for qualified workers. Companies are looking for people with a variety of skills, including quantum computing theory, quantum algorithms, and quantum software development. Bridging this gap is crucial to unlocking the true potential of quantum technologies.
</p>

<!-- ------------------------------------------------------------------------- -->

<h2>Our Solution</h2>

<p align="center"><b>“Bridging the gap between quantum computation industry need and students in the field of quantum computing by means of an interactive quantum sandbox game.”</b></p>

<p>
We are trying to bridge the gap between the quantum computation industry needs and students in the field of quantum computing by means of a quantum sandbox game that allows the player to learn the concepts of quantum computing from basics to advanced algorithms through puzzles and mining.
</p>

<!-- ------------------------------------------------------------------------- -->

<h2>How our game is different from regular platformer games</h2>

- The behavior of players and enemies works through the control of the Quantum Circuit. 
- Each Level is designed to teach the player the concepts of quantum computing and algorithms from basics to advance by means of a topic introduction at the beginning of the level and then apply that topic throughout the level and in the Mini-Challenge at the end of each level which has to be solved by the player to unlock the next level.
- Players can run the game on different simulators and real quantum computing devices by various providers.
- Players can design, save, and play their own custom levels made by them. They can also share these levels with their friends through our web platform and quantum computing community.

<!-- ------------------------------------------------------------------------- -->

<h2>Current Stage and Future Plans</h2>

<p>
Originally built for the Quantum Games Hackathon, the game has since been rebuilt on top of <a href="https://pypi.org/project/qcge/" target="_blank">qcge</a> (the reusable Quantum Circuit Game Engine extracted from it) and now runs on <b>both desktop and the browser</b> from one codebase. It ships with <b>5 story levels</b> plus an in-game <b>level creator</b> (build and play unlimited custom levels) and the <b>TSP/QUBO challenge</b>. The quantum subsystems are dual-backend: real Qiskit / D-Wave on desktop, pure-Python simulators in the browser (see <b>Tech stack &amp; runtimes</b>).
</p>

<p>
 We want endless creative possibilities, like Terraria or Minecraft - a sandbox with a choose-your-own-adventure storyline where players mine qubits, gates, and power-ups. Next steps: richer per-level concept tutorials, more enemies/algorithms, an "run on a real QPU" mode (via the qcge IBM backend / a D-Wave token), and sharing custom levels with the community.
</p>

<!-- ------------------------------------------------------------------------- -->

<h2>Competition</h2>

<p>
The first quantum software game was Cat-Box-Scissors, developed in 2017 by IBM researcher James Wootton. Since then many quantum games like Quantum Oddysey and Hello Quantum have been published based on one quantum concept or another. Most of these quantum games are just puzzle-based or only cover some specific concept of quantum computation.
</p>

<p>
QuantaVania’s aim is to teach players quantum computation to the player in a sequential way from basics to advance not only through puzzles but through platformer and sandbox-like experiences. We allow players to create and share their own custom level through our web community platform bringing a shared and collaborative learning experience.
</p>
