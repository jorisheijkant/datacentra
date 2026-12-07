import sys

import torch
from tqdm import tqdm

from functions.patches import (create_blend_weight, cut_patches, list_patch_corners,
                               pad_image, to_tensor)
from variables import config


class ChangeDetector:
    def __init__(self, device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        sys.path.append(str(config.CF_DIR))
        from models.ChangeFormer import ChangeFormerV6

        self.model = ChangeFormerV6(embed_dim=256)
        # WARNING: weights_only=False unpickles the file; only load the authors' release.
        state = torch.load(config.CHECKPOINT, map_location="cpu", weights_only=False)
        self.model.load_state_dict(state["model_G_state_dict"])
        self.model.to(self.device).eval()

    @torch.inference_mode()
    def predict(self, before, after):
        height, width = before.shape[:2]
        margin = config.PATCH - config.STRIDE
        first, second = to_tensor(pad_image(before)), to_tensor(pad_image(after))
        weight = create_blend_weight()
        total = torch.zeros(first.shape[1:])
        norm = torch.zeros(first.shape[1:])
        corners = list_patch_corners(*first.shape[1:])

        starts = range(0, len(corners), config.BATCH)
        for start in tqdm(starts, desc="Comparing images", unit="batch", leave=False):
            batch = corners[start:start + config.BATCH]
            probabilities = self._predict_batch(cut_patches(first, batch),
                                                cut_patches(second, batch))
            for (y, x), probability in zip(batch, probabilities):
                total[y:y + config.PATCH, x:x + config.PATCH] += probability * weight
                norm[y:y + config.PATCH, x:x + config.PATCH] += weight

        blended = total / norm.clamp_min(1e-6)
        return blended[margin:margin + height, margin:margin + width].numpy()

    def _predict_batch(self, before, after):
        output = self.model(before.to(self.device), after.to(self.device))[-1]
        return output.softmax(1)[:, 1].cpu()
