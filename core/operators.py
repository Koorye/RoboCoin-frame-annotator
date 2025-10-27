"""
Base classes and implementations for various operators used in frame annotation.
"""

import copy
import numpy as np
import os
from abc import ABC, abstractmethod

from .configuration_operators import (
    BaseOperatorConfig,
    PositionOperatorConfig,
    AngleOperatorConfig,
    GripperOperatorConfig,
    PositionRotationOperatorConfig,
    AngleRotationOperatorConfig,
    MovementOperatorConfig,
    GripperMovementOperatorConfig,
    VelocityOperatorConfig,
    AccelerationOperatorConfig,
    GripperSummaryOperatorConfig,
    MovementSummaryOperatorConfig,
    GripperMovementSummaryOperatorConfig,
    VelocitySummaryOperatorConfig,
    AccelerationSummaryOperatorConfig,
    KeepAnnotationOperatorConfig,
)

from .transforms import (
    quaternion_to_euler,
    matrix6d_to_euler,
    matrix_to_euler,
    position_subtract,
    position_rotate,
    euler_add,
)


def get_default_lerobot_root():
    return os.path.join(os.path.expanduser('~'), '.cache', 'huggingface', 'lerobot')


class BaseOperator(ABC):
    """Abstract base class for operators processing sequential data with sliding windows.
    This class provides core functionality to apply operations over frames and annotations using a sliding window approach. 
    Concrete operators must implement the `_operate` method.
    Params:
        name (str): Identifier for the operator's output in annotations
        window_size (int): Number of frames/annotations to include in processing window
    """

    config_class = BaseOperatorConfig
    name = "base_operator"

    def __init__(
        self, 
        config: BaseOperatorConfig,
    ):
        self.config = config

    @abstractmethod
    def _operate(self, frame_window, annotation_window):
        """Abstract method defining the core operation logic (implemented by subclasses).
        Params:
            frame_window: List of frames in current window
            annotation_window: Corresponding list of annotations
        Returns:
            Result of the operation to store in annotations
        """
        pass

    def operate(self, episode, annotations):
        """Main processing pipeline applying the operator to entire episode.
        Steps:
        1. Split data into sliding windows
        2. Apply _operate() to each window
        3. Store results in annotations dictionary
        Params:
            episode: Sequential list of input frames
            annotations: Parallel list of annotation dictionaries
        Returns:
            Updated annotations with operator results added
        """
        frame_windows, annotation_windows = self._split_windows(episode, annotations)

        results = []
        for frame_window, annotation_window in zip(frame_windows, annotation_windows):
            result = self._operate(frame_window, annotation_window)
            results.append(result)

        for result, annotation in zip(results, annotations):
            annotation[self.config.name] = result

        return annotations

    def _split_windows(self, episode, annotations):
        """Create sliding windows with padding for initial frames.
        For window_size=3:
        - Index 0: [a, a, a]  (padded with duplicates)
        - Index 1: [a, a, b]
        - Index 2: [a, b, c]
        - Index 3: [b, c, d]
        - Index 4: [c, d, e]
        Args:
            episode: List of input frames
            annotations: List of annotation dictionaries
        Returns:
            Tuple of (frame_windows, annotation_windows) where each window
            contains exactly window_size elements
        """
        # Handle trivial case (window_size=1)
        if self.config.window_size <= 1:
            return [[frame] for frame in episode], [[annotation] for annotation in annotations]
        
        frame_windows, annotation_windows = [], []
        for i in range(len(episode)):
            # Calculate window boundaries
            start = max(0, i - self.config.window_size + 1)
            frame_window = episode[start:i + 1]
            annotation_window = annotations[start:i + 1]

            # Pad beginning with duplicates if window is undersized
            if len(frame_window) < self.config.window_size:
                frame_window = [copy.deepcopy(frame_window[0])] * (self.config.window_size - len(frame_window)) + frame_window
                annotation_window = [copy.deepcopy(annotation_window[0])] * (self.config.window_size - len(annotation_window)) + annotation_window

            frame_windows.append(frame_window)
            annotation_windows.append(annotation_window)

        return frame_windows, annotation_windows


class PositionOperator(BaseOperator):
    def __init__(
        self,
        config: PositionOperatorConfig,
    ):
        super().__init__(config)
        self.config = config
    
    def _operate(self, frame_window, annotation_window):
        curr_xyz = frame_window[-1][self.config.state_key][self.config.xyz_range[0]:self.config.xyz_range[1]]
        return list(curr_xyz)


class AngleOperator(BaseOperator):
    def __init__(
        self,
        config: AngleOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        curr_rpy = frame_window[-1][self.config.state_key][self.config.rpy_range[0]:self.config.rpy_range[1]]

        if len(curr_rpy) == 4:
            curr_rpy = quaternion_to_euler(curr_rpy)
        if len(curr_rpy) == 6:
            curr_rpy = matrix6d_to_euler(curr_rpy)
        elif len(curr_rpy) == 9:
            curr_rpy = matrix_to_euler(curr_rpy)
        elif len(curr_rpy) == 3:
            pass
        else:
            raise ValueError(f"Unsupported angle representation with length {len(curr_rpy)}")

        
        return list(curr_rpy)


class GripperOperator(BaseOperator):
    def __init__(
        self,
        config: GripperOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        curr_gripper = frame_window[-1][self.config.state_key][self.config.gripper_indice]
        return curr_gripper


class PositionRotationOperator(BaseOperator):
    def __init__(
        self,
        config: PositionRotationOperatorConfig,
    ):
        super().__init__(config)
        self.config = config
    
    def _operate(self, frame_window, annotation_window):
        curr_pos = annotation_window[-1][self.config.position_key]
        aligned_pos = position_rotate(curr_pos, self.config.rotation_euler)
        return aligned_pos


class AngleRotationOperator(BaseOperator):
    def __init__(
        self,
        config: AngleRotationOperatorConfig,
    ):
        super().__init__(config)
        self.config = config
    
    def _operate(self, frame_window, annotation_window):
        curr_rpy = annotation_window[-1][self.config.angle_key]
        aligned_rpy = euler_add(curr_rpy, self.config.rotation_euler)
        return aligned_rpy


class MovementOperator(BaseOperator):
    def __init__(
        self,
        config: MovementOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        if self.config.window_size < 2:
            return 0.0

        prev_xyz = annotation_window[0][self.config.position_key]
        curr_xyz = annotation_window[-1][self.config.position_key]
        return position_subtract(curr_xyz, prev_xyz)


class GripperMovementOperator(BaseOperator):
    def __init__(
        self,
        config: GripperMovementOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        if self.config.window_size < 2:
            return 0.0

        prev_gripper = annotation_window[0][self.config.gripper_key]
        curr_gripper = annotation_window[-1][self.config.gripper_key]
        return curr_gripper - prev_gripper


class VelocityOperator(BaseOperator):
    def __init__(
        self,
        config: VelocityOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        return np.linalg.norm(annotation_window[-1][self.config.movement_key]).item()


class AccelerationOperator(BaseOperator):
    def __init__(
        self,
        config: AccelerationOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        if self.config.window_size < 2:
            return 0.0
        
        prev_vel = annotation_window[0][self.config.velocity_key]
        curr_vel = annotation_window[-1][self.config.velocity_key]
        accel = (curr_vel - prev_vel)
        return accel


class GripperSummaryOperator(BaseOperator):
    def __init__(
        self,
        config: GripperSummaryOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        gripper = annotation_window[-1][self.config.gripper_key]
        if gripper > self.config.threshold:
            return 'open'
        else:
            return 'closed'


class MovementSummaryOperator(BaseOperator):
    def __init__(
        self,
        config: MovementSummaryOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        dx, dy, dz = annotation_window[-1][self.config.movement_key]
        if max(abs(dx), abs(dy), abs(dz)) < self.config.threshold:
            return 'stationary'
        
        if abs(dx) > abs(dy) and abs(dx) > abs(dz):
            if dx > 0:
                return 'right'
            else:
                return 'left'
        elif abs(dy) > abs(dx) and abs(dy) > abs(dz):
            if dy > 0:
                return 'forward'
            else:
                return 'backward'
        elif abs(dz) > abs(dx) and abs(dz) > abs(dy):
            if dz > 0:
                return 'up'
            else:
                return 'down'
        else:
            return 'stationary'


class GripperMovementSummaryOperator(BaseOperator):
    def __init__(
        self,
        config: GripperMovementSummaryOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        movement = annotation_window[-1][self.config.gripper_movement_key]
        if movement > self.config.threshold:
            return 'opening'
        elif movement < -self.config.threshold:
            return 'closing'
        else:
            return 'holding'


class VelocitySummaryOperator(BaseOperator):
    def __init__(
        self,
        config: VelocitySummaryOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        vel = annotation_window[-1][self.config.velocity_key]
        if vel < self.config.slow_threshold:
            return 'stationary'
        elif vel < self.config.fast_threshold:
            return 'slow'
        else:
            return 'fast'


class AccelerationSummaryOperator(BaseOperator):
    def __init__(
        self,
        config: AccelerationSummaryOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        accel = annotation_window[-1][self.config.acceleration_key]
        if accel < -self.config.threshold:
            return 'decelerating'
        elif accel > self.config.threshold:
            return 'accelerating'
        else:
            return 'constant'


class KeepAnnotationOperator(BaseOperator):
    def __init__(
        self,
        config: KeepAnnotationOperatorConfig,
    ):
        super().__init__(config)
        self.config = config

    def _operate(self, frame_window, annotation_window):
        curr_annotation = annotation_window[-1]
        return {key: curr_annotation[key] for key in self.config.keys if key in curr_annotation}


# class SceneDescriptionOperator(BaseOperator):
#     def __init__(
#         self, 
#         scene_description_dir,
#         *args,
#         **kwargs,
#     ):
#         super().__init__(*args, **kwargs)
#         self._scene_descriptions = self._load_scene_descriptions(scene_description_dir)
#         self._task_meta = self._load_task_meta(os.path.join(get_default_lerobot_root(), self.repo_id, 'meta', 'tasks.jsonl'))
    
#     def _operate(self, frame_window, annotation_window):
#         task_index = annotation_window[-1]['task_index']
#         task = self._task_meta[task_index].replace('.', '')
#         return self._scene_descriptions[task]

#     def _load_scene_descriptions(self, dir):
#         desc = {}
#         for file in os.listdir(dir):
#             if file.endswith('.yaml') or file.endswith('.yml'):
#                 path = os.path.join(dir, file)
#                 with open(path) as f:
#                     data = yaml.safe_load(f)
#                 desc[file.split('.')[0]] = data['scene']
#         return desc
    
#     def _load_task_meta(self, path):
#         with open(path) as f:
#             lines = f.readlines()
#         task_map = {}
#         for line in lines:
#             data = json.loads(line)
#             task_map[data['task_index']] = data['task']
#         return task_map


# class SubtaskOperator(BaseOperator):
#     def __init__(
#         self,
#         subtask_annotation_path,
#         *args,
#         **kwargs
#     ):
#         super().__init__(*args, **kwargs)
#         self._annotations = self._load_subtask_annotations(subtask_annotation_path)
    
#     def _operate(self, frame_window, annotation_window):
#         episode_index = annotation_window[-1]['episode_index']
#         frame_index = annotation_window[-1]['frame_index']
#         subtasks = self._annotations[episode_index]
#         for start, end, label in subtasks:
#             if start <= frame_index <= end:
#                 return label
#         return 'none'
    
#     def _load_subtask_annotations(self, path):
#         with open(path) as f:
#             data = json.load(f)
#         annotations = {}
#         for episode in data:
#             episode_index = int(episode['video'].split('episode_')[1].split('.')[0])
#             subtasks = episode['videoLabels']
#             subtasks = [
#                 (
#                     subtask['ranges'][0]['start'] - 1,
#                     subtask['ranges'][0]['end'] - 1,
#                     subtask['timelinelabels'][0].lower()
#                 )
#                 for subtask in subtasks
#             ]
#             annotations[episode_index] = subtasks
#         return annotations


# def make_operator_from_config(config):
#     op_type = config['type']
#     del config['type']

#     if op_type == 'position':
#         return PositionOperator(**config)
#     elif op_type == 'angle':
#         return AngleOperator(**config)
#     elif op_type == 'gripper':
#         return GripperOperator(**config)
#     elif op_type == 'position_rotation':
#         return PositionRotationOperator(**config)
#     elif op_type == 'angle_rotation':
#         return AngleRotationOperator(**config)
#     elif op_type == 'movement':
#         return MovementOperator(**config)
#     elif op_type == 'gripper_movement':
#         return GripperMovementOperator(**config)
#     elif op_type == 'velocity':
#         return VelocityOperator(**config)
#     elif op_type == 'acceleration':
#         return AccelerationOperator(**config)
#     elif op_type == 'gripper_summary':
#         return GripperSummaryOperator(**config)
#     elif op_type == 'movement_summary':
#         return MovementSummaryOperator(**config)
#     elif op_type == 'gripper_movement_summary':
#         return GripperMovementSummaryOperator(**config)
#     elif op_type == 'velocity_summary':
#         return VelocitySummaryOperator(**config)
#     elif op_type == 'acceleration_summary':
#         return AccelerationSummaryOperator(**config)
#     elif op_type == 'keep_annotation':
#         return KeepAnnotationOperator(**config)
#     # elif op_type == 'scene_description':
#     #     return SceneDescriptionOperator(**config)
#     # elif op_type == 'subtask':
#     #     return SubtaskOperator(**config)
#     else:
#         raise ValueError(f"Unknown operator type: {op_type}")

def make_operator_from_config(config: BaseOperatorConfig) -> BaseOperator:
    if isinstance(config, PositionOperatorConfig):
        return PositionOperator(config)
    elif isinstance(config, AngleOperatorConfig):
        return AngleOperator(config)
    elif isinstance(config, GripperOperatorConfig):
        return GripperOperator(config)
    elif isinstance(config, PositionRotationOperatorConfig):
        return PositionRotationOperator(config)
    elif isinstance(config, AngleRotationOperatorConfig):
        return AngleRotationOperator(config)
    elif isinstance(config, MovementOperatorConfig):
        return MovementOperator(config)
    elif isinstance(config, GripperMovementOperatorConfig):
        return GripperMovementOperator(config)
    elif isinstance(config, VelocityOperatorConfig):
        return VelocityOperator(config)
    elif isinstance(config, AccelerationOperatorConfig):
        return AccelerationOperator(config)
    elif isinstance(config, GripperSummaryOperatorConfig):
        return GripperSummaryOperator(config)
    elif isinstance(config, MovementSummaryOperatorConfig):
        return MovementSummaryOperator(config)
    elif isinstance(config, GripperMovementSummaryOperatorConfig):
        return GripperMovementSummaryOperator(config)
    elif isinstance(config, VelocitySummaryOperatorConfig):
        return VelocitySummaryOperator(config)
    elif isinstance(config, AccelerationSummaryOperatorConfig):
        return AccelerationSummaryOperator(config)
    elif isinstance(config, KeepAnnotationOperatorConfig):
        return KeepAnnotationOperator(config)
    else:
        raise ValueError(f"Unknown operator config type: {type(config)}")