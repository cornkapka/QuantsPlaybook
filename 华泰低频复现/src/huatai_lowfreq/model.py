"""Shared-GRU multi-task model and the report's correlation loss."""

from __future__ import annotations

import torch
from torch import nn


class SharedGRUMultiTask(nn.Module):
    def __init__(self, input_size: int = 6, hidden_size: int = 30,
                 horizon: int = 1, tasks: int = 3, share_gru: bool = True):
        super().__init__()
        self.share_gru = share_gru
        self.gru = nn.GRU(input_size, hidden_size, batch_first=True)
        if not share_gru:
            self.gru_week = nn.GRU(input_size, hidden_size, batch_first=True)
            self.gru_month = nn.GRU(input_size, hidden_size, batch_first=True)
        self.norms = nn.ModuleList([nn.BatchNorm1d(hidden_size) for _ in range(tasks)])
        self.heads = nn.ModuleList([nn.Linear(hidden_size, horizon) for _ in range(tasks)])

    def forward(self, day, week, month):
        outputs = []
        for i, x in enumerate((day, week, month)):
            encoder = self.gru if (i == 0 or self.share_gru) else (self.gru_week if i == 1 else self.gru_month)
            _, h = encoder(x)
            h = self.norms[i](h[-1])
            outputs.append(self.heads[i](h))
        return torch.stack(outputs, dim=1)


def _corr(x, y, eps=1e-8):
    x = x - x.mean(dim=0, keepdim=True)
    y = y - y.mean(dim=0, keepdim=True)
    return (x * y).mean(dim=0) / (x.square().mean(dim=0).sqrt() * y.square().mean(dim=0).sqrt() + eps)


def correlation_loss(pred_tasks, target, lam: float = 0.01):
    pred = pred_tasks
    task_ic = torch.stack([_corr(pred[:, i], target).mean() for i in range(pred.shape[1])])
    diversity = torch.stack([_corr(pred[:, i], pred[:, j]).mean()
                             for i in range(pred.shape[1]) for j in range(i + 1, pred.shape[1])])
    return -task_ic.sum() + lam * diversity.sum()

