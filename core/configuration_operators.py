"""
Configuration dataclasses for various annotator operators.
"""

import draccus
import math
from dataclasses import dataclass, field
from typing import List


@dataclass
class OperatorConfig(draccus.ChoiceRegistry):
    pass


@OperatorConfig.register_subclass("base_operator")
@dataclass
class BaseOperatorConfig(OperatorConfig):
    """
    Base configuration for an operator.
    General workflow of an operator:
    1. Split data into sliding windows
    2. Apply to each window
    3. Store results in annotations dictionary
    For window_size=3:
    - Index 0: [a, a, a]  (padded with duplicates)
    - Index 1: [a, a, b]
    - Index 2: [a, b, c]
    - Index 3: [b, c, d]
    Params:
    - name (str): Name of the operator.
    - window_size (int): Size of the window for the operator.
    """
    name: str
    window_size: int = 1


@OperatorConfig.register_subclass("position_operator")
@dataclass
class PositionOperatorConfig(BaseOperatorConfig):
    """
    Configuration for position operator, which extracts position data.
    Params:
    - state_key (str): Key to access the state in the observation.
    - xyz_range (tuple): Range of indices for x, y, z coordinates.
    e.g.
    Input Data:
    {
        "observation.state": [[x0, y0, z0, r0, p0, y0, g0], ...],
    }
    Output Data:
    {
        "position": [[x0, y0, z0], ...],
    }
    """
    state_key: str = "observation.state"
    xyz_range: tuple = (0, 3)


@OperatorConfig.register_subclass("angle_operator")
@dataclass
class AngleOperatorConfig(BaseOperatorConfig):
    """
    Configuration for angle operator, which extracts angle data.
    Output data is in roll, pitch, yaw format.
    - Length 4: quaternion [x, y, z, w] -> [r, p, y]
    - Length 6: rotation matrix 3x2 -> [r, p, y]
    - Length 9: rotation matrix 3x3 -> [r, p, y]
    Params:
    - state_key (str): Key to access the state in the observation.
    - rpy_range (tuple): Range of indices for roll, pitch, yaw angles.
    e.g.
    Input Data:
    {
        "observation.state": [[x0, y0, z0, r0, p0, y0, g0], ...],
    }
    Output Data:
    {
        "angle": [[r0, p0, y0], ...],
    }
    """
    state_key: str = "observation.state"
    rpy_range: tuple = (3, 9)


@OperatorConfig.register_subclass("gripper_operator")
@dataclass
class GripperOperatorConfig(BaseOperatorConfig):
    """
    Configuration for gripper operator, which extracts gripper state data.
    Params:
    - state_key (str): Key to access the state in the observation.
    - gripper_indice (int): Index of the gripper state in the observation state.
    e.g.
    Input Data:
    {
        "observation.state": [[x0, y0, z0, r0, p0, y0, g0], ...],
    }
    Output Data:
    {
        "gripper": [g0, g1, ...],
    }
    """
    state_key: str = "observation.state"
    gripper_indice: int = 9


@OperatorConfig.register_subclass("position_rotation_operator")
@dataclass
class PositionRotationOperatorConfig(BaseOperatorConfig):
    """
    Configuration for position rotation operator, which apply a rotation to position data.
    Params:
    - position_key (str): Key to access the position data.
    - rotation_euler (tuple): Euler angles (roll, pitch, yaw) for rotation
    e.g.
    Input Data:
    {
        "position": [[x0, y0, z0], ...],
    }
    Output Data:
    {
        "position_rotated": [[x0 * r + y0 * s, -x0 * s + y0 * r, z0], ...],
    }
    """
    position_key: str = "position"
    rotation_euler: tuple = (0, 0, 0.5 * math.pi)


@OperatorConfig.register_subclass("angle_rotation_operator")
@dataclass
class AngleRotationOperatorConfig(BaseOperatorConfig):
    """
    Configuration for angle rotation operator, which apply a rotation to angle data.
    Params:
    - angle_key (str): Key to access the angle data.
    - rotation_euler (tuple): Euler angles (roll, pitch, yaw) for rotation
    e.g.
    Input Data:
    {
        "angle": [[r0, p0, y0], ...],
    }
    Output Data:
    {
        "angle_rotated": [[r0 * r + p0 * s, -r0 * s + p0 * r, y0], ...],
    }
    """
    angle_key: str = "angle"
    rotation_euler: tuple = (0, 0, 0.5 * math.pi)


@OperatorConfig.register_subclass("movement_operator")
@dataclass
class MovementOperatorConfig(BaseOperatorConfig):
    """
    Configuration for movement operator, which computes movement from position data.
    Params:
    - position_key (str): Key to access the position data.
    e.g.
    Input Data:
    {
        "position": [[x0, y0, z0], ...],
    }
    Output Data:
    {
        "movement": [[x1 - x0, y1 - y0, z1 - z0], ...],
    }
    """
    position_key: str = "position"


@OperatorConfig.register_subclass("gripper_movement_operator")
@dataclass
class GripperMovementOperatorConfig(BaseOperatorConfig):
    """
    Configuration for gripper movement operator, which computes gripper movement from gripper data.
    Params:
    - gripper_key (str): Key to access the gripper data.
    e.g.
    Input Data:
    {
        "gripper": [g0, g1, ...],
    }
    Output Data:
    {
        "gripper_movement": [g1 - g0, g2 - g1, ...],
    }
    """
    gripper_key: str = "gripper"


@OperatorConfig.register_subclass("velocity_operator")
@dataclass
class VelocityOperatorConfig(BaseOperatorConfig):
    """
    Configuration for velocity operator, which computes velocity from movement data.
    Params:
    - movement_key (str): Key to access the movement data.
    e.g.
    Input Data:
    {
        "movement": [[dx0, dy0, dz0], ...],
    }
    Output Data:
    {
        "velocity": [((dx1 - dx0)^2 + (dy1 - dy0)^2 + (dz1 - dz0)^2)^0.5, ...],
    }
    """
    movement_key: str = "movement"


@OperatorConfig.register_subclass("acceleration_operator")
@dataclass
class AccelerationOperatorConfig(BaseOperatorConfig):
    """
    Configuration for acceleration operator, which computes acceleration from velocity data.
    Params:
    - velocity_key (str): Key to access the velocity data.
    e.g.
    Input Data:
    {
        "velocity": [v0, v1, ...],
    }
    Output Data:
    {
        "acceleration": [v1 - v0, v2 - v1, ...],
    }
    """
    velocity_key: str = "velocity"


@OperatorConfig.register_subclass("gripper_summary_operator")
@dataclass
class GripperSummaryOperatorConfig(BaseOperatorConfig):
    """
    Configuration for gripper summary operator, which summarizes gripper data.
    - gripper value >= threshold -> "open"
    - gripper value < threshold -> "closed"
    Params:
    - gripper_key (str): Key to access the gripper data.
    - threshold (float): Threshold to determine open/close state.
    e.g. (threshold=0.5)
    Input Data:
    {
        "gripper": [0.1, 0.4, 0.7, ...],
    }
    Output Data:
    {
        "gripper_summary": ["closed", "closed", "open", ...],
    }
    """
    gripper_key: str = "gripper"
    threshold: float = 0.5


@OperatorConfig.register_subclass("movement_summary_operator")
@dataclass
class MovementSummaryOperatorConfig(BaseOperatorConfig):
    """
    Configuration for movement summary operator, which summarizes movement data.
    Find the dominant direction of movement along x, y, z axes.
    - x: "left" if movement < -threshold, "right" if movement > threshold
    - y: "down" if movement < -threshold, "up" if movement > threshold
    - z: "backward" if movement < -threshold, "forward" if movement > threshold
    Params:
    - movement_key (str): Key to access the movement data.
    - threshold (float): Threshold to determine significant movement.
    e.g. (threshold=0.001)
    Input Data:
    {
        "movement": [[0.01, 0.005, 0.001], [0.0005, 0.0003, 0.0001], ...],
    }
    Output Data:
    {
        "movement_summary": ["right", "stationary", ...],
    }
    """
    movement_key: str = "movement"
    threshold: float = 1e-3


@OperatorConfig.register_subclass("gripper_movement_summary_operator")
@dataclass
class GripperMovementSummaryOperatorConfig(BaseOperatorConfig):
    """
    Configuration for gripper movement summary operator, which summarizes gripper movement data.
    - gripper movement >= threshold -> "opening"
    - gripper movement <= -threshold -> "closing"
    - otherwise -> "stationary"
    Params:
    - gripper_movement_key (str): Key to access the gripper movement data.
    - threshold (float): Threshold to determine opening/closing/stationary state.
    e.g. (threshold=0.01)
    Input Data:
    {
        "gripper_movement": [0.02, -0.03, 0.005, ...],
    }
    Output Data:
    {
        "gripper_movement_summary": ["opening", "closing", "stationary", ...],
    }
    """
    gripper_movement_key: str = "gripper_movement"
    threshold: float = 0.01


@OperatorConfig.register_subclass("velocity_summary_operator")
@dataclass
class VelocitySummaryOperatorConfig(BaseOperatorConfig):
    """
    Configuration for velocity summary operator, which summarizes velocity data.
    - velocity < slow_threshold -> "stationary"
    - slow_threshold <= velocity <= fast_threshold -> "slow"
    - velocity > fast_threshold -> "fast"
    Params:
    - velocity_key (str): Key to access the velocity data.
    - slow_threshold (float): Threshold to determine slow velocity.
    - fast_threshold (float): Threshold to determine fast velocity.
    e.g. (slow_threshold=0.001, fast_threshold=0.005)
    Input Data:
    {
        "velocity": [0.0005, 0.003, 0.01, ...],
    }
    Output Data:
    {
        "velocity_summary": ["stationary", "slow", "fast", ...],
    }
    """
    velocity_key: str = "velocity"
    slow_threshold: float = 1e-3
    fast_threshold: float = 5e-3


@OperatorConfig.register_subclass("acceleration_summary_operator")
@dataclass
class AccelerationSummaryOperatorConfig(BaseOperatorConfig):
    """
    Configuration for acceleration summary operator, which summarizes acceleration data.
    - acceleration < - threshold -> "decelerating"
    - -threshold <= acceleration <= threshold -> "stationary"
    - acceleration > threshold -> "accelerating"
    Params:
    - acceleration_key (str): Key to access the acceleration data.
    - threshold (float): Threshold to determine stationary/moving state.
    e.g. (threshold=0.0001)
    Input Data:
    {
        "acceleration": [-0.0002, 0.0, 0.0003, ...],
    }
    Output Data:
    {
        "acceleration_summary": ["decelerating", "stationary", "accelerating", ...],
    }
    """
    acceleration_key: str = "acceleration"
    threshold: float = 1e-4


@OperatorConfig.register_subclass("keep_annotation_operator")
@dataclass
class KeepAnnotationOperatorConfig(BaseOperatorConfig):
    """
    Configuration for keep annotation operator, which keeps specified keys in the output.
    Params:
    - keys (List[str]): List of keys to keep in the output.
    e.g.
    Input Data:
    {
        "position": [...],
        "angle": [...],
        "gripper": [...],
        "velocity": [...],
    }
    Output Data:
    {
        "position": [...],
        "gripper": [...],
    }
    """
    keys: List[str] = field(default_factory=list)