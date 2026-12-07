import numpy as np
import torch

from variables import config


def pad_image(image):
    margin = config.PATCH - config.STRIDE
    height, width = image.shape[:2]
    bottom = margin + (-(height + margin) % config.STRIDE)
    right = margin + (-(width + margin) % config.STRIDE)
    return np.pad(image, ((margin, bottom), (margin, right), (0, 0)), mode="reflect")


def to_tensor(rgb):
    tensor = torch.from_numpy(rgb.copy()).permute(2, 0, 1).float() / 255
    return (tensor - 0.5) / 0.5


def list_patch_corners(height, width):
    return [(y, x) for y in range(0, height - config.PATCH + 1, config.STRIDE)
            for x in range(0, width - config.PATCH + 1, config.STRIDE)]


def cut_patches(tensor, corners):
    size = config.PATCH
    return torch.stack([tensor[:, y:y + size, x:x + size] for y, x in corners])


def create_blend_weight():
    ramp = torch.hann_window(config.PATCH, periodic=False).clamp_min(1e-3)
    return torch.outer(ramp, ramp)
