"""
physics.py — Pendulum physics engine using Euler-Cromer integration
PendulumSim | Made by Noor Ul Amin
"""

import math
from dataclasses import dataclass, field
from typing import Optional, List, Tuple
from collections import deque
from assets import MAX_TRAIL, GRAVITY, PHYSICS_SUBSTEPS


@dataclass
class PendulumNode:
    """Single pendulum arm / bob."""
    angle: float          # radians from downward vertical
    angle_vel: float = 0.0
    length: float = 150.0  # pixels
    mass: float = 1.0
    damping: float = 0.002
    color: tuple = (79, 195, 247)
    trail: deque = field(default_factory=lambda: deque(maxlen=MAX_TRAIL))
    children: List["PendulumNode"] = field(default_factory=list)

    # runtime
    x: float = 0.0        # absolute screen position (computed)
    y: float = 0.0

    def bob_pos(self, px: float, py: float) -> Tuple[float, float]:
        """Compute bob position from pivot (px, py)."""
        return (
            px + self.length * math.sin(self.angle),
            py + self.length * math.cos(self.angle),
        )


class PendulumChain:
    """
    A chain of pendulum nodes attached to a fixed pivot point.
    Supports arbitrary depth branching.
    """

    def __init__(self, pivot_x: float, pivot_y: float,
                 nodes: Optional[List[PendulumNode]] = None):
        self.pivot_x = pivot_x
        self.pivot_y = pivot_y
        self.nodes: List[PendulumNode] = nodes or []
        self.paused = False

    # ── Physics ──────────────────────────────────────────────────────────────

    def _step_node(self, node: PendulumNode, px: float, py: float, dt: float,
                   parent_angle_vel: float = 0.0):
        """Euler-Cromer step for a single node (simple pendulum from its pivot)."""
        g = GRAVITY
        # Angular acceleration: -(g/L)*sin(θ) - damping*dθ/dt
        alpha = -(g / node.length) * math.sin(node.angle) - node.damping * node.angle_vel
        node.angle_vel += alpha * dt
        node.angle += node.angle_vel * dt
        bx, by = node.bob_pos(px, py)
        node.x, node.y = bx, by
        node.trail.append((bx, by))
        for child in node.children:
            self._step_node(child, bx, by, dt)

    def step(self, dt: float):
        if self.paused:
            return
        sub_dt = dt / PHYSICS_SUBSTEPS
        for _ in range(PHYSICS_SUBSTEPS):
            for node in self.nodes:
                self._step_node(node, self.pivot_x, self.pivot_y, sub_dt)

    def reset_trails(self):
        def _clear(node):
            node.trail.clear()
            for c in node.children:
                _clear(c)
        for n in self.nodes:
            _clear(n)

    def reset(self, angles: Optional[List[float]] = None):
        """Reset to initial angles (flat list, breadth-first)."""
        def _reset(node, ang_iter):
            try:
                node.angle = next(ang_iter)
            except StopIteration:
                pass
            node.angle_vel = 0.0
            node.trail.clear()
            for c in node.children:
                _reset(c, ang_iter)
        ang_iter = iter(angles or [])
        for n in self.nodes:
            _reset(n, ang_iter)


# ─────────────────────────────────────────────────────────────────────────────
# Double-pendulum: coupled equations (more accurate chaos)
# ─────────────────────────────────────────────────────────────────────────────

class DoublePendulum:
    """
    Coupled double pendulum using proper equations of motion.
    Gives true chaotic behaviour.
    """

    def __init__(self, pivot_x: float, pivot_y: float,
                 L1=180, L2=180, m1=1.0, m2=1.0,
                 a1=math.pi / 2, a2=math.pi / 2 + 0.01,
                 damping=0.001,
                 color1=(79, 195, 247), color2=(124, 77, 255)):
        self.pivot_x = pivot_x
        self.pivot_y = pivot_y
        self.L1, self.L2 = L1, L2
        self.m1, self.m2 = m1, m2
        self.a1, self.a2 = a1, a2
        self.v1, self.v2 = 0.0, 0.0
        self.damping = damping
        self.color1 = color1
        self.color2 = color2
        self.trail1: deque = deque(maxlen=MAX_TRAIL)
        self.trail2: deque = deque(maxlen=MAX_TRAIL)
        self.paused = False
        self._update_positions()

    def _update_positions(self):
        self.x1 = self.pivot_x + self.L1 * math.sin(self.a1)
        self.y1 = self.pivot_y + self.L1 * math.cos(self.a1)
        self.x2 = self.x1 + self.L2 * math.sin(self.a2)
        self.y2 = self.y1 + self.L2 * math.cos(self.a2)

    def _derivatives(self, a1, a2, v1, v2):
        g = GRAVITY
        L1, L2, m1, m2 = self.L1, self.L2, self.m1, self.m2
        d = a1 - a2
        denom1 = (m1 + m2) * L1 - m2 * L1 * math.cos(d) ** 2
        denom2 = (L2 / L1) * denom1

        da1 = v1
        da2 = v2

        num1 = (-m2 * L1 * v1 * v1 * math.sin(d) * math.cos(d)
                + m2 * g * math.sin(a2) * math.cos(d)
                - m2 * L2 * v2 * v2 * math.sin(d)
                - (m1 + m2) * g * math.sin(a1))
        dv1 = num1 / denom1 - self.damping * v1

        num2 = ((m1 + m2) * L1 * v1 * v1 * math.sin(d)
                - (m1 + m2) * g * math.sin(a2)
                + (m1 + m2) * g * math.sin(a1) * math.cos(d)
                + m2 * L2 * v2 * v2 * math.sin(d) * math.cos(d))
        dv2 = num2 / denom2 - self.damping * v2

        return da1, da2, dv1, dv2

    def _rk4_step(self, dt: float):
        a1, a2, v1, v2 = self.a1, self.a2, self.v1, self.v2
        k1 = self._derivatives(a1, a2, v1, v2)
        k2 = self._derivatives(a1 + dt/2*k1[0], a2 + dt/2*k1[1],
                                v1 + dt/2*k1[2], v2 + dt/2*k1[3])
        k3 = self._derivatives(a1 + dt/2*k2[0], a2 + dt/2*k2[1],
                                v1 + dt/2*k2[2], v2 + dt/2*k2[3])
        k4 = self._derivatives(a1 + dt*k3[0], a2 + dt*k3[1],
                                v1 + dt*k3[2], v2 + dt*k3[3])
        self.a1 += dt/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0])
        self.a2 += dt/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1])
        self.v1 += dt/6*(k1[2]+2*k2[2]+2*k3[2]+k4[2])
        self.v2 += dt/6*(k1[3]+2*k2[3]+2*k3[3]+k4[3])

    def step(self, dt: float):
        if self.paused:
            return
        sub_dt = dt / PHYSICS_SUBSTEPS
        for _ in range(PHYSICS_SUBSTEPS):
            self._rk4_step(sub_dt)
        self._update_positions()
        self.trail1.append((self.x1, self.y1))
        self.trail2.append((self.x2, self.y2))

    def reset(self, a1=math.pi/2, a2=math.pi/2+0.01):
        self.a1, self.a2 = a1, a2
        self.v1, self.v2 = 0.0, 0.0
        self.trail1.clear()
        self.trail2.clear()
        self._update_positions()
