# RoboCoin帧级标注工具

[English](README.md) | [中文](README_zh-CN.md)

## 概述

RoboCoin-frame-annotator是一个用于处理机器人操作数据集的帧级标注工具。它通过一系列可配置的算子（Operators）从原始数据中提取、计算和生成各种标注信息，如位置、角度、速度、加速度等物理量及其语义描述

核心功能：
- 可配置算子流：用户可以通过配置文件定义一系列算子及其参数，灵活调整标注流程
- ​物理量计算​：计算移动距离、速度、加速度等物理量
- ​语义标注​：生成人类可读的动作描述（如"打开"、"关闭"、"加速"等）

**整体工作流程**：
1. 初始化配置：加载用户定义的算子流配置文件
2. 数据扫描：遍历数据集中的每个episode文件
3. 处理每个episode：对每个episode应用算子流，生成标注
4. 应用算子流：依次执行配置的算子，处理数据并生成标注字段
5. 保存结果：将标注结果保存为新的数据文件

```mermaid
flowchart LR
    A[开始] --> B[初始化配置]
    B --> C[扫描数据文件]
    C --> D[处理每个episode]
    D --> E[应用算子流]
    E --> F[保存标注结果]
    F --> G[结束]
    
    style A fill:#4CAF50,stroke:#333
    style G fill:#F44336,stroke:#333
```

**算子流工作原理**：
1. 初始化空的标注数据结构
2. 依次获取配置的每个算子
3. 对当前标注数据应用算子，生成新的标注字段
4. 将新字段追加到标注数据中
5. 重复步骤2-4，直到所有算子处理完毕
6. 返回完整的标注结果

```mermaid
flowchart LR
    A[开始] --> C[空标注数据]
    C --> D{是否还有算子?}
    
    D -->|是| E[获取下一个算子]
    E --> F[算子处理数据]
    F --> G[追加新字段到标注数据]
    G --> D
    
    D -->|否| H[保存完整标注结果]
    H --> I[结束]
    
    style A fill:#4CAF50,stroke:#333
    style I fill:#F44336,stroke:#333
    style H fill:#2196F3,stroke:#333
```

**项目结构**：

```
lerobot_annotator/
├── core/
│   ├── __init__.py
│   ├── configuration_lerobot_annotator.py  # 主配置类
│   ├── lerobot_annotator.py                # 主入口类
│   ├── configuration_operators.py          # 算子配置类
│   ├── operators.py                        # 算子实现
│   └── transforms.py                       # 数学变换工具
├─ README.md
├─ README_zh-CN.md
└─ requirements.txt
```

## 安装方法

```bash
pip install -r requirements.txt
```

## 使用方法

1. 配置算子流：编辑配置文件，定义所需的算子及其参数

    **配置文件结构**：

    ```yaml
    repo_id: your/repo_id # 数据集仓库ID
    video_backend: 'pyav' # 可选，指定视频处理后端
    operators: # 列表，定义算子流
    - type: operator_type
        name: operator_name
        window_size: window_size_value
        # 其他算子参数...

    # 其他算子配置...
    ```

    **算子功能说明**（详见`core/configuration_operators.py`）：

    | 算子类型 | 功能描述 | 输入数据 | 输出数据 |
    |---------|----------|-------------|-------------|
    | **position_operator** | 从状态数据中提取位置信息 | 状态数组 | 三维坐标列表 |
    | **angle_operator** | 从状态数据中提取角度信息并转换为欧拉角 | 状态数组（四元数/旋转矩阵） | 欧拉角列表 |
    | **gripper_operator** | 从状态数据中提取夹爪状态 | 状态数组 | 标量值 |
    | **position_rotation_operator** | 对位置坐标应用旋转变换 | 三维坐标 | 旋转后的三维坐标 |
    | **angle_rotation_operator** | 对角度值应用旋转变换 | 欧拉角 | 旋转后的欧拉角 |
    | **movement_operator** | 计算位置移动向量 | 连续位置坐标 | 三维移动向量 |
    | **gripper_movement_operator** | 计算夹爪状态变化量 | 连续夹爪状态值 | 标量变化值 |
    | **velocity_operator** | 计算移动速度（移动向量的模） | 移动向量 | 标量速度值 |
    | **acceleration_operator** | 计算加速度（速度变化率） | 连续速度值 | 标量加速度值 |
    | **gripper_summary_operator** | 生成夹爪状态摘要（开/合） | 夹爪状态值 | 分类标签 |
    | **movement_summary_operator** | 生成移动方向摘要 | 移动向量 | 方向分类标签 |
    | **gripper_movement_summary_operator** | 生成夹爪动作摘要（打开中/关闭中） | 夹爪变化量 | 动作分类标签 |
    | **velocity_summary_operator** | 生成速度状态摘要（静止/慢速/快速） | 速度值 | 速度等级标签 |
    | **acceleration_summary_operator** | 生成加速度状态摘要（加速/减速/匀速） | 加速度值 | 加速度状态标签 |
    | **keep_annotation_operator** | 保留指定标注字段 | 任意标注数据 | 筛选后的标注数据 |

    **算子参数说明**（详见`core/configuration_operators.py`）：

    | 算子类型 | 参数名 | 类型 | 默认值 | 描述 |
    |---------|--------|------|--------|------|
    | 通用 | name | str | 无 | 算子名称，用于存储结果的键名 |
    |  | window_size | int | 1 | 滑动窗口大小 |
    | position_operator | state_key | str | "observation.state" | 状态数据在观测中的键名 |
    |  | xyz_range | tuple | (0, 3) | XYZ坐标在状态数组中的索引范围 |
    | angle_operator | state_key | str | "observation.state" | 状态数据在观测中的键名 |
    |  | rpy_range | tuple | (3, 9) | 滚转、俯仰、偏航角度在状态数组中的索引范围 |
    | gripper_operator | state_key | str | "observation.state" | 状态数据在观测中的键名 |
    |  | gripper_indice | int | 9 | 夹爪状态在状态数组中的索引位置 |
    | position_rotation_operator | position_key | str | "position" | 输入位置数据的键名 |
    |  | rotation_euler | tuple | (0, 0, 0.5*math.pi) | 旋转的欧拉角（滚转、俯仰、偏航） |
    | angle_rotation_operator | angle_key | str | "angle" | 输入角度数据的键名 |
    |  | rotation_euler | tuple | (0, 0, 0.5*math.pi) | 旋转的欧拉角（滚转、俯仰、偏航） |
    | movement_operator | position_key | str | "position" | 输入位置数据的键名 |
    | gripper_movement_operator | gripper_key | str | "gripper" | 输入夹爪数据的键名 |
    | velocity_operator | movement_key | str | "movement" | 输入移动数据的键名 |
    | acceleration_operator | velocity_key | str | "velocity" | 输入速度数据的键名 |
    | gripper_summary_operator | gripper_key | str | "gripper" | 输入夹爪数据的键名 |
    |  | threshold | float | 0.5 | 判断夹爪开合的阈值 |
    | movement_summary_operator | movement_key | str | "movement" | 输入移动数据的键名 |
    |  | threshold | float | 1e-3 | 判断移动显著性的阈值 |
    | gripper_movement_summary_operator | gripper_movement_key | str | "gripper_movement" | 输入夹爪移动数据的键名 |
    |  | threshold | float | 0.01 | 判断夹爪移动状态的阈值 |
    | velocity_summary_operator | velocity_key | str | "velocity" | 输入速度数据的键名 |
    |  | slow_threshold | float | 1e-3 | 判断慢速的阈值 |
    |  | fast_threshold | float | 5e-3 | 判断快速的阈值 |
    | acceleration_summary_operator | acceleration_key | str | "acceleration" | 输入加速度数据的键名 |
    |  | threshold | float | 1e-4 | 判断加速度状态的阈值 |
    | keep_annotation_operator | keys | List[str] | [] | 需要保留在输出中的键名列表 |

    一个完整的配置文件示例：`config/realman.yaml`

    ```yaml
    repo_id: 'realman/eval_v1_anno'
    video_backend: 'pyav'
    operators:
    <!-- 提取左手位置，索引8~11 -->
    - type: 'position_operator'
        name: 'position_left'
        window_size: 1
        state_key: 'observation.state'
        xyz_range: [8, 11]
    <!-- 提取右手位置，索引25~28 -->
    - type: 'position_operator'
        name: 'position_right'
        window_size: 1
        state_key: 'observation.state'
        xyz_range: [25, 28]
    <!-- 提取左手角度，索引11~17，6D旋转矩阵，将保存为欧拉角 -->
    - type: 'angle_operator'
        name: 'angle_left'
        window_size: 1
        state_key: 'observation.state'
        rpy_range: [11, 17]
    <!-- 提取右手角度，索引28~34，6D旋转矩阵，将保存为欧拉角 -->
    - type: 'angle_operator'
        name: 'angle_right'
        window_size: 1
        state_key: 'observation.state'
        rpy_range: [28, 34]
    <!-- 提取左手夹爪状态，索引7 -->
    - type: 'gripper_operator'
        name: 'gripper_left'
        window_size: 1
        state_key: 'observation.state'
        gripper_indice: 7
    <!-- 提取右手夹爪状态，索引24 -->
    - type: 'gripper_operator'
        name: 'gripper_right'
        window_size: 1
        state_key: 'observation.state'
        gripper_indice: 24
    <!-- 将左手位置旋转为右手坐标系，围绕z轴正方向顺时针旋转90度 -->
    - type: 'position_rotation_operator'
        name: 'position_aligned_left'
        window_size: 1
        position_key: 'position_left'
        rotation_euler: [0, 0, 1.570795]
    <!-- 将右手位置旋转为右手坐标系，围绕z轴正方向顺时针旋转90度 -->
    - type: 'position_rotation_operator'
        name: 'position_aligned_right'
        window_size: 1
        position_key: 'position_right'
        rotation_euler: [0, 0, 1.570795]
    <!-- 根据左手对齐后的位置计算移动向量，窗口尺寸3表示计算过去3帧的差值 -->
    - type: 'movement_operator'
        name: 'movement_left'
        window_size: 3
        position_key: 'position_aligned_left'
    <!-- 根据右手对齐后的位置计算移动向量，窗口尺寸3表示计算过去3帧的差值 -->
    - type: 'movement_operator'
        name: 'movement_right'
        window_size: 3
        position_key: 'position_aligned_right'
    <!-- 根据左手移动向量计算速度 -->
    - type: 'velocity_operator'
        name: 'velocity_left'
        window_size: 1
        movement_key: 'movement_left'
    <!-- 根据右手移动向量计算速度 -->
    - type: 'velocity_operator'
        name: 'velocity_right'
        window_size: 1
        movement_key: 'movement_right'
    <!-- 根据左手速度计算加速度，窗口尺寸2表示计算过去2帧的差值 -->
    - type: 'acceleration_operator'
        name: 'acceleration_left'
        window_size: 2
        velocity_key: 'velocity_left'
    <!-- 根据右手速度计算加速度，窗口尺寸2表示计算过去2帧的差值 -->
    - type: 'acceleration_operator'
        name: 'acceleration_right'
        window_size: 2
        velocity_key: 'velocity_right'
    <!-- 根据左手夹爪状态计算夹爪变化量，窗口尺寸3表示计算过去3帧的差值 -->
    - type: 'gripper_movement_operator'
        name: 'gripper_movement_left'
        window_size: 3
        gripper_key: 'gripper_left'
    <!-- 根据右手夹爪状态计算夹爪变化量，窗口尺寸3表示计算过去3帧的差值 -->
    - type: 'gripper_movement_operator'
        name: 'gripper_movement_right'
        window_size: 3
        gripper_key: 'gripper_right'
    <!-- 生成左手夹爪状态摘要，大于等于600为打开，否则为关闭 -->
    - type: 'gripper_summary_operator'
        name: 'gripper_summary_left'
        gripper_key: 'gripper_left'
        threshold: 600
    <!-- 生成右手夹爪状态摘要，大于等于600为打开，否则为关闭 -->
    - type: 'gripper_summary_operator'
        name: 'gripper_summary_right'
        gripper_key: 'gripper_right'
        threshold: 600
    <!-- 生成左手移动方向摘要，小于2e-3为静止，大于阈值则根据方向分类 -->
    - type: 'movement_summary_operator'
        name: 'movement_summary_left'
        movement_key: 'movement_left'
        threshold: 2e-3
    <!-- 生成右手移动方向摘要，小于2e-3为静止，大于阈值则根据方向分类 -->
    - type: 'movement_summary_operator'
        name: 'movement_summary_right'
        movement_key: 'movement_right'
        threshold: 2e-3
    <!-- 生成左手夹爪动作摘要，变化量大于10为打开中，小于-10为关闭中，否则为保持 -->
    - type: 'gripper_movement_summary_operator'
        name: 'gripper_movement_summary_left'
        gripper_movement_key: 'gripper_movement_left'
        threshold: 10
    <!-- 生成右手夹爪动作摘要，变化量大于10为打开中，小于-10为关闭中，否则为保持 -->
    - type: 'gripper_movement_summary_operator'
        name: 'gripper_movement_summary_right'
        gripper_movement_key: 'gripper_movement_right'
        threshold: 10
    <!-- 生成左手速度状态摘要，小于2e-3为静止，介于2e-3和5e-3为慢速，大于5e-3为快速 -->
    - type: 'velocity_summary_operator'
        name: 'velocity_summary_left'
        velocity_key: 'velocity_left'
        slow_threshold: 2e-3
        fast_threshold: 5e-3
    <!-- 生成右手速度状态摘要，小于2e-3为静止，介于2e-3和5e-3为慢速，大于5e-3为快速 -->
    - type: 'velocity_summary_operator'
        name: 'velocity_summary_right'
        velocity_key: 'velocity_right'
        slow_threshold: 2e-3
        fast_threshold: 5e-3
    <!-- 生成左手加速度状态摘要，小于-2e-3为减速，大于2e-3为加速，否则为匀速 -->
    - type: 'acceleration_summary_operator'
        name: 'acceleration_summary_left'
        acceleration_key: 'acceleration_left'
        threshold: 2e-3
    <!-- 生成右手加速度状态摘要，小于-2e-3为减速，大于2e-3为加速，否则为匀速 -->
    - type: 'acceleration_summary_operator'
        name: 'acceleration_summary_right'
        acceleration_key: 'acceleration_right'
        threshold: 2e-3
    ```

2. 运行标注工具：

    ```bash
    python script/annotate_lerobot.py --config_path <path_to_config_file>
    ```

    示例：

    ```bash
    python script/annotate_lerobot.py --config_path configs/realman.yaml
    ```

3. 完成运行后，标注结果将保存在指定的数据集目录的`annotations`子目录中：
```
├── README.md
├── annotations # 标注结果目录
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

标注文件示例`episode_000000.json`（仅展示中间某帧数据）：
```json
[
    ...
    {
        "episode_index": 0,
        "frame_index": 157,
        "task_index": 0,
        "position_left": [ // 左手位置
            -0.19460099935531616,
            0.4238260090351105,
            -0.1629839986562729
        ],
        "position_right": [ // 右手位置
            0.1548050045967102,
            0.4163169860839844,
            -0.10792899876832962
        ],
        "angle_left": [ // 左手角度（欧拉角）
            94.69032346455407,
            70.84952158911723,
            50.0317163823594
        ],
        "angle_right": [ // 右手角度（欧拉角）
            169.60908802539942,
            43.33734483324808,
            -48.06047885817667
        ],
        "gripper_left": 121.0, // 左手夹爪状态
        "gripper_right": 863.0, // 右手夹爪状态
        "position_aligned_left": [ // 左手位置（对齐为右手系）
            -0.20614583707278772,
            0.41833231854863545,
            -0.1629839986562729
        ],
        "position_aligned_right": [ // 右手位置（对齐为右手系）
            0.14333470438201518,
            0.4204040733270317,
            -0.10792899876832962
        ],
        "movement_left": [ // 左手移动向量
            0.0011775592327304962,
            -0.000259821407352423,
            0.005013003945350647
        ],
        "movement_right": [ // 右手移动向量
            -0.0005190108285848538,
            0.000321885159255908,
            0.0007440000772476196
        ],
        "velocity_left": 0.00515600246958907, // 左手速度
        "velocity_right": 0.0009625582636297929, // 右手速度
        "acceleration_left": -0.0017230382234499821, // 左手加速度
        "acceleration_right": -0.0003556550138393242, // 右手加速度
        "gripper_movement_left": 0.0, // 左手夹爪变化量
        "gripper_movement_right": 0.0, // 右手夹爪变化量
        "gripper_summary_left": "closed", // 左手夹爪状态摘要
        "gripper_summary_right": "open", // 右手夹爪状态摘要
        "movement_summary_left": "up", // 左手移动方向摘要
        "movement_summary_right": "stationary", // 右手移动方向摘要
        "gripper_movement_summary_left": "holding", // 左手夹爪动作摘要
        "gripper_movement_summary_right": "holding", // 右手夹爪动作摘要
        "velocity_summary_left": "fast", // 左手速度状态摘要
        "velocity_summary_right": "stationary", // 右手速度状态摘要
        "acceleration_summary_left": "constant", // 左手加速度状态摘要
        "acceleration_summary_right": "constant" // 右手加速度状态摘要
    },
    ...
]
```

## 致谢

感谢[LeRobot](https://github.com/huggingface/lerobot)提供的数据格式支持！