"""Experimental binary verifier for a single proposed math step.

Pass prompt tokens only, through the assistant prefix. The model never sees a
reference verdict during scoring. A positive logit accepts the proposal, a
negative logit rejects it, and an exact tie is undecided.
"""
from __future__ import annotations

import torch
from torch import Tensor, nn
from torch.nn import functional as F


class StepHead(nn.Linear):
    """A scalar projection initialized to the model's yes-minus-no logit."""

    @classmethod
    def from_digits(cls, projection: nn.Linear, zero: int, one: int, *, trainable: bool = True) -> StepHead:
        weight = projection.weight
        if not (0 <= zero < len(weight) and 0 <= one < len(weight) and zero != one):
            raise ValueError("Expected two different vocabulary indices")
        head = cls(weight.shape[1], 1, device=weight.device, dtype=torch.float32)
        with torch.no_grad():
            head.weight.copy_((weight[one].float() - weight[zero].float()).unsqueeze(0))
            head.bias.zero_()
            if projection.bias is not None:
                head.bias.copy_(projection.bias[one].float() - projection.bias[zero].float())
        return head.requires_grad_(trainable)

    def forward(self, hidden: Tensor) -> Tensor:
        """Keep subtraction and classification in FP32 under mixed precision."""
        if hidden.ndim != 2 or hidden.size(-1) != self.in_features:
            raise ValueError("Expected one prompt vector per row")
        with torch.autocast(device_type=hidden.device.type, enabled=False):
            return super().forward(hidden.float()).squeeze(-1)

    def score(self, decoder: nn.Module, input_ids: Tensor, attention_mask: Tensor) -> Tensor:
        """Classify the last real token with either left or right padding."""
        if input_ids.ndim != 2 or input_ids.shape != attention_mask.shape or not input_ids.numel():
            raise ValueError("Expected nonempty aligned prompt tensors")
        mask = attention_mask.bool()
        if not torch.equal(mask, attention_mask) or not mask.any(dim=1).all():
            raise ValueError("Expected a binary mask with a prompt in every row")
        positions = (mask.long().cumsum(-1) - 1).masked_fill(~mask, 0)
        hidden = decoder(input_ids=input_ids, attention_mask=attention_mask,
                         position_ids=positions, use_cache=False).last_hidden_state
        rows = torch.arange(input_ids.size(0), device=input_ids.device)
        last = mask.size(1) - 1 - mask.flip(1).long().argmax(dim=1)
        return self(hidden[rows, last])


def paired_binary_loss(scores: Tensor, labels: Tensor) -> Tensor:
    """Rank each sound proposal above its fault and supervise both verdicts."""
    if scores.ndim != 1 or scores.shape != labels.shape or not scores.numel() or scores.numel() % 2:
        raise ValueError("Expected one score and label per row in adjacent pairs")
    binary = labels.float().reshape(-1, 2)
    if not ((binary == 0) | (binary == 1)).all() or not (binary.sum(dim=1) == 1).all():
        raise ValueError("Each pair must contain one sound and one faulty step")
    logits = scores.float().reshape(-1, 2)
    margin = (logits * (2 * binary - 1)).sum(dim=1)
    return F.softplus(-margin).mean() + 0.5 * F.binary_cross_entropy_with_logits(logits, binary)
