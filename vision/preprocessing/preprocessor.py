"""
Frame Preprocessor Module
=========================
Handles image manipulation required before passing frames to the ML models.
Specifically resizing (with letterboxing) and color space conversion.
"""

from typing import Tuple

import cv2
import numpy as np


class FramePreprocessor:
    """
    Preprocesses frames for YOLO and other models.
    """

    def __init__(self, target_size: Tuple[int, int] = (640, 640)):
        """
        Args:
            target_size: Desired (width, height) for the model input.
        """
        self.target_size = target_size

    def letterbox(self, img: np.ndarray, color: Tuple[int, int, int] = (114, 114, 114)) -> Tuple[np.ndarray, float, Tuple[float, float]]:
        """
        Resize image to target_size while keeping aspect ratio. 
        Pads the remaining area with a solid color.
        
        Args:
            img: Input BGR image (H, W, C)
            color: Padding color, default is YOLO's standard gray (114, 114, 114).
            
        Returns:
            Tuple of:
                - Padded and resized image
                - Resize ratio used
                - Padding added (pad_width, pad_height)
        """
        shape = img.shape[:2]  # current shape [height, width]
        new_w, new_h = self.target_size

        # Scale ratio (new / old)
        r = min(new_w / shape[1], new_h / shape[0])

        # Compute padding
        new_unpad = int(round(shape[1] * r)), int(round(shape[0] * r))
        dw, dh = new_w - new_unpad[0], new_h - new_unpad[1]  # wh padding

        # Divide padding to place image in center
        dw /= 2
        dh /= 2

        if shape[::-1] != new_unpad:  # resize
            img = cv2.resize(img, new_unpad, interpolation=cv2.INTER_LINEAR)
            
        top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
        left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
        
        img = cv2.copyMakeBorder(img, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)
        
        return img, r, (dw, dh)

    def process(self, frame_bgr: np.ndarray) -> np.ndarray:
        """
        Run the standard preprocessing pipeline:
        1. Letterbox resize
        2. Convert BGR to RGB
        
        Args:
            frame_bgr: Original frame from cv2.VideoCapture
            
        Returns:
            Preprocessed RGB frame
        """
        # 1. Resize and pad
        img, _, _ = self.letterbox(frame_bgr)
        
        # 2. Convert BGR to RGB
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # 3. We leave normalization (0-1) and transposition (HWC to CHW) 
        # to the specific detector wrapper (e.g. YOLO wrapper) as some frameworks
        # do this automatically.
        
        return img
