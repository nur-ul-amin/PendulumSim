# PendulumSim

PendulumSim is a comprehensive desktop application developed in Python using the Pygame library for building and simulating pendulum systems. It provides a robust, interactive environment to explore classical mechanics and chaotic systems, featuring a customizable builder, adjustable physics properties, and a curated gallery of preset pendulums.

## Features

- **Custom Pendulum Builder**: Create custom pendulum configurations by adding pivots and dragging connections to form complex multi-node systems.
- **Adjustable Physics Parameters**: Modify environmental gravity, individual node mass, rod length, and damping coefficient in real-time.
- **Preset Gallery**: Quick access to predefined simulations including Simple Pendulums, Double Pendulums, Triple Pendulums, Coupled Pendulums, Harmonographs, and Chaos Gardens.
- **Accurate Simulation**: Utilizes robust numerical integration techniques to simulate both periodic and true chaotic behaviors.
- **Visual Customization**: Toggle motion trails with multiple modes (short, long, rainbow) and customize bob sizes and colors for enhanced tracking.
- **Dynamic Camera Controls**: Supports canvas panning and zooming for managing large scale simulations.

## Requirements

- Python 3.12 or higher
- Pygame 2.6.1 or higher

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/nur-ul-amin/PendulumSim.git
   ```
2. Navigate to the project directory:
   ```bash
   cd PendulumSim
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the main application script to start the simulator:

```bash
python main.py
```

## Application Controls

- **F11**: Toggle Fullscreen Mode
- **ESC**: Return to the Main Menu / Cancel Current Action
- **Del**: Delete Selected Node (in Builder Mode)
- **Right-Click + Drag**: Pan the Canvas (in Builder Mode)
- **Mouse Scroll Wheel**: Zoom In and Out (in Builder Mode)
- **Spacebar**: Toggle Simulation Pause State
