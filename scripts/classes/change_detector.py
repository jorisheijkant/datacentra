"""ChangeFormerV6 inference on image pairs of any size."""
import sys

import numpy as np
import torch

from variables import config


class ChangeDetector:
    def __init__(self, device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        sys.path.append(str(config.CF_DIR))
        from models.ChangeFormer import ChangeFormerV6

        self.model = ChangeFormerV6(embed_dim=256)
        # The checkpoint is a pickle with numpy scalars; it comes from the authors' release.
        state = torch.load(config.CHECKPOINT, map_location="cpu", weights_only=False)
        self.model.load_state_dict(state["model_G_state_dict"])
        self.model.to(self.device).eval()

    def _tensor(self, rgb):
        t = torch.from_numpy(rgb.copy()).permute(2, 0, 1).float() / 255
        return (t - 0.5) / 0.5

    @torch.inference_mode()
    def predict(self, before, after):
        """Change probability per pixel for two aligned HxWx3 uint8 images.

        Runs on overlapping patches and blends them, to avoid seams at patch edges.
        """
        size, stride = config.PATCH, config.STRIDE
        h, w = before.shape[:2]
        # mirror-pad so every real pixel is also seen away from a patch border
        pad = size - stride
        ph = pad + (-(h + pad) % stride) + pad
        pw = pad + (-(w + pad) % stride) + pad
        widths = ((pad, ph - pad), (pad, pw - pad), (0, 0))
        a = self._tensor(np.pad(before, widths, mode="reflect"))
        b = self._tensor(np.pad(after, widths, mode="reflect"))

        ramp = torch.hann_window(size, periodic=False).clamp_min(1e-3)
        weight = torch.outer(ramp, ramp)
        total = torch.zeros(a.shape[1:])
        norm = torch.zeros(a.shape[1:])

        spots = [(y, x) for y in range(0, a.shape[1] - size + 1, stride)
                 for x in range(0, a.shape[2] - size + 1, stride)]
        for i in range(0, len(spots), config.BATCH):
            chunk = spots[i:i + config.BATCH]
            xa = torch.stack([a[:, y:y + size, x:x + size] for y, x in chunk]).to(self.device)
            xb = torch.stack([b[:, y:y + size, x:x + size] for y, x in chunk]).to(self.device)
            probs = self.model(xa, xb)[-1].softmax(1)[:, 1].cpu()
            for (y, x), p in zip(chunk, probs):
                total[y:y + size, x:x + size] += p * weight
                norm[y:y + size, x:x + size] += weight

        return (total / norm.clamp_min(1e-6))[pad:pad + h, pad:pad + w].numpy()
