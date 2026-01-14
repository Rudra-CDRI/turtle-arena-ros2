# 🐢 Turtle Arena: ROS 2 Autonomous Hunter

An autonomous ROS 2 Humble project where a master turtle uses **Proportional Control ($K_P$)** and **Nearest-Neighbor Logic** to hunt down and "catch" other turtles spawned in the arena.

---

## 🏗️ Project Architecture
This project consists of two main packages:
1. **`turtle_master_interface`**: Custom `msg` and `srv` definitions for turtle data and catching logic.
2. **`turtle_master`**: 
   - `turtle_spawner.py`: Manages the lifecycle of target turtles.
   - `turtle_catcher.py`: The "brain" that calculates Euclidean distance and heading errors to navigate.



---

## 🚀 Installation & Setup

### Prerequisites
- ROS 2 Humble on Ubuntu 22.04
- `turtlesim` package installed

### Build Instructions
```bash
# Clone the repository into your workspace src folder
cd ~/turtle_arena_ws/src
git clone [https://github.com/Rudra-CDRI/turtle-arena-ros2.git](https://github.com/Rudra-CDRI/turtle-arena-ros2.git) .

# Move back to workspace root and build
cd ..
colcon build --symlink-install
source install/setup.bash