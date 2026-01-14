# 🐢 The Turtle Arena (ROS 2 Humble)

![ROS 2 Version](https://img.shields.io/badge/ROS_2-Humble-3499cd.svg)
![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Build System](https://img.shields.io/badge/Build-colcon-orange.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**DEMO VIDEO:** \

[Demo_video_turtle_arena.webm](https://github.com/user-attachments/assets/45dcc021-380d-4ac5-9b87-f735342e9f6a)


**The Turtle Arena** is a robotics application designed to demonstrate autonomous multi-node coordination and control theory within the ROS 2 framework. The core objective is a "predator-prey" simulation where an autonomous agent (the Catcher) dynamically identifies, tracks, and intercepts randomly spawned targets using proportional control logic.

---

## 🏗️ System Architecture

To ensure modularity and separation of concerns, the project is divided into two distinct ROS 2 packages:

### 1. `turtle_master_interface` (CMake)
Acts as the **Data Contract** for the system. This package handles the compilation of custom ROS interfaces.
* **`Turtle.msg`**: Defines the state of a single turtle (Name, X, Y, Theta).
* **`TurtleArray.msg`**: A dynamic array of all active turtles in the arena.
* **`CatchTurtle.srv`**: Service definition to handle the "catch" event logic.

### 2. `turtle_master` (Python)
Contains the executable logic and control algorithms.
* **`turtle_spawner`**: Manages the global state, spawns prey, and publishes the `TurtleArray`.
* **`turtle_catcher`**: The autonomous agent that consumes the array and computes velocity commands.

---

## 🧠 Control Algorithms

The "Brain" of the autonomous agent operates on a high-frequency control loop (approx. 5Hz).

### 🎯 1. Nearest-Neighbor Target Acquisition
The agent does not follow a FIFO queue. Instead, it calculates the Euclidean Distance to every active turtle and locks onto the closest one:

$$d = \sqrt{(x_{target} - x)^2 + (y_{target} - y)^2}$$

### ⚙️ 2. Proportional Control (P-Controller)
Two independent P-controllers modulate the agent's velocity to ensure smooth deceleration and accurate turning:

* **Linear Velocity ($v$):** Proportional to distance error.
* **Angular Velocity ($\omega$):** Proportional to heading error ($\Delta\theta$).

### 🔄 3. Angle Normalization
To prevent the "Spinning Glitch" (inefficient rotation), the heading error is normalized to ensure the agent always turns the shortest way:

$$\text{error} = (\text{error} + \pi) \pmod{2\pi} - \pi$$

---

## 📂 Repository Structure

The project follows a **Workspace Root** strategy, tracking the source code while ignoring build artifacts.

```text
turtle_arena_ws/
├── src/
│   ├── turtle_master/           # Python logic package
│   └── turtle_master_interface/ # Custom message package
├── .gitignore                   # Ignores build/, install/, log/
├── README.md
└── (Build Artifacts)            # Generated locally, not tracked
