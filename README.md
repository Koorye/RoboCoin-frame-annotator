# RoboCoin-frame-annotator

[English](README.md) | [中文](README_zh-CN.md)

## Overview

The RoboCoin-frame-annotator is a frame-level annotation tool for processing robotic manipulation datasets. It extracts, calculates, and generates various annotation information such as positions, angles, velocities, accelerations, and their semantic descriptions from raw data through a series of configurable operators.

**Core features**:
- Configurable operator pipeline: Users can define a sequence of operators and their parameters through configuration files, allowing flexible adjustment of the annotation process
- Physical quantity calculation: Computes physical quantities like movement distance, velocity, acceleration, etc.
- Semantic annotation: Generates human-readable action descriptions (e.g., "opening", "closing", "accelerating")

**Overall workflow**:
1. Initialize configuration: Load user-defined operator pipeline configuration file
2. Scan data: Traverse each episode file in the dataset
3. Process each episode: Apply the operator pipeline to each episode to generate annotations
4. Apply operator pipeline: Execute configured operators sequentially to process data and generate annotation fields
5. Save results: Save annotation results as new data files

```mermaid
flowchart LR
    A[Start] --> B[Init Config]
    B --> C[Scan Data]
    C --> D[Process Episode]
    D --> E[Apply Operator Pipeline]
    E --> F[Save Annotation]
    F --> G[End]
    
    style A fill:#4CAF50,stroke:#333
    style G fill:#F44336,stroke:#333
```

**Operator pipeline workflow**:
1. Initialize empty annotation data structure
2. Sequentially retrieve each configured operator
3. Apply operator to current annotation data to generate new annotation fields
4. Append new fields to annotation data
5. Repeat steps 2-4 until all operators are processed
6. Return complete annotation results

```mermaid
flowchart LR
    A[Start] --> C[Empty Annotation Data]
    C --> D{More operators?}
    
    D -->|Yes| E[Get Next Operator]
    E --> F[Operator Processes Data]
    F --> G[Append New Fields]
    G --> D
    
    D -->|No| H[Save Annotation]
    H --> I[End]
    
    style A fill:#4CAF50,stroke:#333
    style I fill:#F44336,stroke:#333
    style H fill:#2196F3,stroke:#333
```

**项目结构**：

```
RoboCoin-frame-annotator/
├── core/
│   ├── __init__.py
│   ├── configuration_lerobot_annotator.py  # Main configuration class
│   ├── lerobot_annotator.py                # Main entry class
│   ├── configuration_operators.py          # Operator configuration class
│   ├── operators.py                        # Operator implementations
│   └── transforms.py                       # Mathematical transformation utilities
├─ README.md
├─ README_zh-CN.md
└─ requirements.txt
```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

1. Configure operator pipeline: Edit configuration file to define required operators and parameters

    **Configuration file structure**：

    ```yaml
    repo_id: your/repo_id # Dataset repository ID
    video_backend: 'pyav' # Optional, specify video processing backend
    operators: # List defining operator pipeline
    - type: operator_type
        name: operator_name
        window_size: window_size_value
        # Other operator parameters...

    # Other operator configurations...
    ```

    **​Operator Function Descriptions**​ (see `core/configuration_operators.py` for details)：

    | Operator Type | Function Description | Input Data | Output Data |
    |---------|----------|-------------|-------------|
    | **position_operator** | Extracts position information from state data | State array | 3D coordinate list |
    | **angle_operator** | Extracts angle information from state data and converts to Euler angles | State array (quaternion/rotation matrix) | Euler angle list |
    | **gripper_operator** | Extracts gripper state from state data | State array | Scalar value |
    | **position_rotation_operator** | Applies rotation transformation to position coordinates | 3D coordinates | Rotated 3D coordinates |
    | **angle_rotation_operator** | Applies rotation transformation to angle values | Euler angles | Rotated Euler angles |
    | **movement_operator** | Calculates position movement vector | Continuous position coordinates | 3D movement vector |
    | **gripper_movement_operator** | Calculates gripper state change amount | Continuous gripper state values | Scalar change value |
    | **velocity_operator** | Calculates movement velocity (magnitude of movement vector) | Movement vector | Scalar velocity value |
    | **acceleration_operator** | Calculates acceleration (rate of velocity change) | Continuous velocity values | Scalar acceleration value |
    | **gripper_summary_operator** | Generates gripper state summary (open/closed) | Gripper state value | Classification label |
    | **movement_summary_operator** | Generates movement direction summary | Movement vector | Direction classification label |
    | **gripper_movement_summary_operator** | Generates gripper action summary (opening/closing) | Gripper change amount | Action classification label |
    | **velocity_summary_operator** | Generates velocity state summary (stationary/slow/fast) | Velocity value | Velocity level label |
    | **acceleration_summary_operator** | Generates acceleration state summary (accelerating/decelerating/constant) | Acceleration value | Acceleration state label |
    | **keep_annotation_operator** | Retains specified annotation fields | Any annotation data | Filtered annotation data |

    **​Operator Parameter Descriptions**​ (see `core/configuration_operators.py` for details):

    | Operator Type | Parameter | Type | Default | Description |
    |---------|--------|------|--------|------|
    | General | name | str | None | Operator name, used as key for storing results |
    |  | window_size | int | 1 | Sliding window size |
    | position_operator | state_key | str | "observation.state" | Key for state data in observation |
    |  | xyz_range | tuple | (0, 3) | Index range for XYZ coordinates in state array |
    | angle_operator | state_key | str | "observation.state" | Key for state data in observation |
    |  | rpy_range | tuple | (3, 9) | Index range for roll, pitch, yaw angles in state array |
    | gripper_operator | state_key | str | "observation.state" | Key for state data in observation |
    |  | gripper_indice | int | 9 | Index position of gripper state in state array |
    | position_rotation_operator | position_key | str | "position" | Key for input position data |
    |  | rotation_euler | tuple | (0, 0, 0.5*math.pi) | Euler angles for rotation (roll, pitch, yaw) |
    | angle_rotation_operator | angle_key | str | "angle" | Key for input angle data |
    |  | rotation_euler | tuple | (0, 0, 0.5*math.pi) | Euler angles for rotation (roll, pitch, yaw) |
    | movement_operator | position_key | str | "position" | Key for input position data |
    | gripper_movement_operator | gripper_key | str | "gripper" | Key for input gripper data |
    | velocity_operator | movement_key | str | "movement" | Key for input movement data |
    | acceleration_operator | velocity_key | str | "velocity" | Key for input velocity data |
    | gripper_summary_operator | gripper_key | str | "gripper" | Key for input gripper data |
    |  | threshold | float | 0.5 | Threshold for determining gripper open/closed state |
    | movement_summary_operator | movement_key | str | "movement" | Key for input movement data |
    |  | threshold | float | 1e-3 | Threshold for determining movement significance |
    | gripper_movement_summary_operator | gripper_movement_key | str | "gripper_movement" | Key for input gripper movement data |
    |  | threshold | float | 0.01 | Threshold for determining gripper movement state |
    | velocity_summary_operator | velocity_key | str | "velocity" | Key for input velocity data |
    |  | slow_threshold | float | 1e-3 | Threshold for slow speed |
    |  | fast_threshold | float | 5e-3 | Threshold for fast speed |
    | acceleration_summary_operator | acceleration_key | str | "acceleration" | Key for input acceleration data |
    |  | threshold | float | 1e-4 | Threshold for determining acceleration state |
    | keep_annotation_operator | keys | List[str] | [] | List of keys to retain in output |

    A complete configuration file example: `config/realman.yaml`

    ```yaml
    repo_id: 'realman/eval_v1_anno'
    video_backend: 'pyav'
    operators:
    <!-- Extract left hand position, indices 8~11 -->
    - type: 'position_operator'
        name: 'position_left'
        window_size: 1
        state_key: 'observation.state'
        xyz_range: [8, 11]
    <!-- Extract right hand position, indices 25~28 -->
    - type: 'position_operator'
        name: 'position_right'
        window_size: 1
        state_key: 'observation.state'
        xyz_range: [25, 28]
    <!-- Extract left hand angles, indices 11~17, 6D rotation matrix, will be saved as Euler angles -->
    - type: 'angle_operator'
        name: 'angle_left'
        window_size: 1
        state_key: 'observation.state'
        rpy_range: [11, 17]
    <!-- Extract right hand angles, indices 28~34, 6D rotation matrix, will be saved as Euler angles -->
    - type: 'angle_operator'
        name: 'angle_right'
        window_size: 1
        state_key: 'observation.state'
        rpy_range: [28, 34]
    <!-- Extract left gripper state, index 7 -->
    - type: 'gripper_operator'
        name: 'gripper_left'
        window_size: 1
        state_key: 'observation.state'
        gripper_indice: 7
    <!-- Extract right gripper state, index 24 -->
    - type: 'gripper_operator'
        name: 'gripper_right'
        window_size: 1
        state_key: 'observation.state'
        gripper_indice: 24
    <!-- Rotate left hand position to right-hand coordinate system, clockwise 90 degrees around positive z-axis -->
    - type: 'position_rotation_operator'
        name: 'position_aligned_left'
        window_size: 1
        position_key: 'position_left'
        rotation_euler: [0, 0, 1.570795]
    <!-- Rotate right hand position to right-hand coordinate system, clockwise 90 degrees around positive z-axis -->
    - type: 'position_rotation_operator'
        name: 'position_aligned_right'
        window_size: 1
        position_key: 'position_right'
        rotation_euler: [0, 0, 1.570795]
    <!-- Calculate movement vector for left hand based on aligned position, window size 3 means difference over past 3 frames -->
    - type: 'movement_operator'
        name: 'movement_left'
        window_size: 3
        position_key: 'position_aligned_left'
    <!-- Calculate movement vector for right hand based on aligned position, window size 3 means difference over past 3 frames -->
    - type: 'movement_operator'
        name: 'movement_right'
        window_size: 3
        position_key: 'position_aligned_right'
    <!-- Calculate velocity based on left hand movement vector -->
    - type: 'velocity_operator'
        name: 'velocity_left'
        window_size: 1
        movement_key: 'movement_left'
    <!-- Calculate velocity based on right hand movement vector -->
    - type: 'velocity_operator'
        name: 'velocity_right'
        window_size: 1
        movement_key: 'movement_right'
    <!-- Calculate acceleration based on left hand velocity, window size 2 means difference over past 2 frames -->
    - type: 'acceleration_operator'
        name: 'acceleration_left'
        window_size: 2
        velocity_key: 'velocity_left'
    <!-- Calculate acceleration based on right hand velocity, window size 2 means difference over past 2 frames -->
    - type: 'acceleration_operator'
        name: 'acceleration_right'
        window_size: 2
        velocity_key: 'velocity_right'
    <!-- Calculate gripper change for left hand based on gripper state, window size 3 means difference over past 3 frames -->
    - type: 'gripper_movement_operator'
        name: 'gripper_movement_left'
        window_size: 3
        gripper_key: 'gripper_left'
    <!-- Calculate gripper change for right hand based on gripper state, window size 3 means difference over past 3 frames -->
    - type: 'gripper_movement_operator'
        name: 'gripper_movement_right'
        window_size: 3
        gripper_key: 'gripper_right'
    <!-- Generate left gripper state summary: open if >=600, otherwise closed -->
    - type: 'gripper_summary_operator'
        name: 'gripper_summary_left'
        gripper_key: 'gripper_left'
        threshold: 600
    <!-- Generate right gripper state summary: open if >=600, otherwise closed -->
    - type: 'gripper_summary_operator'
        name: 'gripper_summary_right'
        gripper_key: 'gripper_right'
        threshold: 600
    <!-- Generate left movement direction summary: stationary if <2e-3, otherwise classified by direction -->
    - type: 'movement_summary_operator'
        name: 'movement_summary_left'
        movement_key: 'movement_left'
        threshold: 2e-3
    <!-- Generate right movement direction summary: stationary if <2e-3, otherwise classified by direction -->
    - type: 'movement_summary_operator'
        name: 'movement_summary_right'
        movement_key: 'movement_right'
        threshold: 2e-3
    <!-- Generate left gripper action summary: opening if change >10, closing if change <-10, otherwise holding -->
    - type: 'gripper_movement_summary_operator'
        name: 'gripper_movement_summary_left'
        gripper_movement_key: 'gripper_movement_left'
        threshold: 10
    <!-- Generate right gripper action summary: opening if change >10, closing if change <-10, otherwise holding -->
    - type: 'gripper_movement_summary_operator'
        name: 'gripper_movement_summary_right'
        gripper_movement_key: 'gripper_movement_right'
        threshold: 10
    <!-- Generate left velocity state summary: stationary if <2e-3, slow if between 2e-3 and 5e-3, fast if >5e-3 -->
    - type: 'velocity_summary_operator'
        name: 'velocity_summary_left'
        velocity_key: 'velocity_left'
        slow_threshold: 2e-3
        fast_threshold: 5e-3
    <!-- Generate right velocity state summary: stationary if <2e-3, slow if between 2e-3 and 5e-3, fast if >5e-3 -->
    - type: 'velocity_summary_operator'
        name: 'velocity_summary_right'
        velocity_key: 'velocity_right'
        slow_threshold: 2e-3
        fast_threshold: 5e-3
    <!-- Generate left acceleration state summary: decelerating if < -2e-3, accelerating if >2e-3, otherwise constant -->
    - type: 'acceleration_summary_operator'
        name: 'acceleration_summary_left'
        acceleration_key: 'acceleration_left'
        threshold: 2e-3
    <!-- Generate right acceleration state summary: decelerating if < -2e-3, accelerating if >2e-3, otherwise constant -->
    - type: 'acceleration_summary_operator'
        name: 'acceleration_summary_right'
        acceleration_key: 'acceleration_right'
        threshold: 2e-3
    ```

2. Run the annotation tool:

    ```bash
    python script/annotate_lerobot.py --config_path <path_to_config_file>
    ```

    Example:

    ```bash
    python script/annotate_lerobot.py --config_path configs/realman.yaml
    ```

3. After the run is complete, the annotation results will be saved in the `annotations` subdirectory of the specified dataset directory:
```
├── README.md
├── annotations # Annotation results directory
│   ├── episode_000000.json
│   ├── episode_000001.json
│   ├── episode_000002.json
│   └── ...
├── data
│   └── chunk-000
│       ├── episode_000000.parquet
│       ├── episode_000001.parquet
│       ├── episode_000002.parquet
│       └── ...
├── meta
│   ├── episodes.jsonl
│   ├── episodes_stats.jsonl
│   ├── info.json
│   └── tasks.jsonl
└── videos
    └── chunk-000
        ├── observation.images.cam_high
        │   ├── episode_000000.mp4
        │   ├── episode_000001.mp4
        │   ├── episode_000002.mp4
        │   └── ...
        ├── observation.images.cam_left_wrist
        │   ├── episode_000000.mp4
        │   ├── episode_000001.mp4
        │   ├── episode_000002.mp4
        │   └── ...
        └── observation.images.cam_right_wrist
            ├── episode_000000.mp4
            ├── episode_000001.mp4
            ├── episode_000002.mp4
            └── ...
```

Annotation file example episode_000000.json(showing data for a middle frame):
```json
[
[
    ...
    {
        "episode_index": 0,
        "frame_index": 157,
        "task_index": 0,
        "position_left": [ // Left hand position
            -0.19460099935531616,
            0.4238260090351105,
            -0.1629839986562729
        ],
        "position_right": [ // Right hand position
            0.1548050045967102,
            0.4163169860839844,
            -0.10792899876832962
        ],
        "angle_left": [ // Left hand angles (Euler)
            94.69032346455407,
            70.84952158911723,
            50.0317163823594
        ],
        "angle_right": [ // Right hand angles (Euler)
            169.60908802539942,
            43.33734483324808,
            -48.06047885817667
        ],
        "gripper_left": 121.0, // Left gripper state
        "gripper_right": 863.0, // Right gripper state
        "position_aligned_left": [ // Left hand position (aligned to right-hand system)
            -0.20614583707278772,
            0.41833231854863545,
            -0.1629839986562729
        ],
        "position_aligned_right": [ // Right hand position (aligned to right-hand system)
            0.14333470438201518,
            0.4204040733270317,
            -0.10792899876832962
        ],
        "movement_left": [ // Left hand movement vector
            0.0011775592327304962,
            -0.000259821407352423,
            0.005013003945350647
        ],
        "movement_right": [ // Right hand movement vector
            -0.0005190108285848538,
            0.000321885159255908,
            0.0007440000772476196
        ],
        "velocity_left": 0.00515600246958907, // Left hand velocity
        "velocity_right": 0.0009625582636297929, // Right hand velocity
        "acceleration_left": -0.0017230382234499821, // Left hand acceleration
        "acceleration_right": -0.0003556550138393242, // Right hand acceleration
        "gripper_movement_left": 0.0, // Left gripper change
        "gripper_movement_right": 0.0, // Right gripper change
        "gripper_summary_left": "closed", // Left gripper state summary
        "gripper_summary_right": "open", // Right gripper state summary
        "movement_summary_left": "up", // Left movement direction summary
        "movement_summary_right": "stationary", // Right movement direction summary
        "gripper_movement_summary_left": "holding", // Left gripper action summary
        "gripper_movement_summary_right": "holding", // Right gripper action summary
        "velocity_summary_left": "fast", // Left velocity state summary
        "velocity_summary_right": "stationary", // Right velocity state summary
        "acceleration_summary_left": "constant", // Left acceleration state summary
        "acceleration_summary_right": "constant" // Right acceleration state summary
    },
    ...
]
]
```

## Acknowledgements

Thanks to [LeRobot](https://github.com/huggingface/lerobot) for data format support!