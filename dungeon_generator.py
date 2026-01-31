#!/usr/bin/env python3
"""Dungeon map generator.

Generates a grid-based dungeon with random rectangular rooms connected by corridors.
Outputs ASCII map where walls are '#', floors are '.', and empty space is ' '."""

from __future__ import annotations

import argparse
import random
from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Room:
    x: int
    y: int
    w: int
    h: int

    @property
    def center(self) -> Tuple[int, int]:
        return (self.x + self.w // 2, self.y + self.h // 2)

    def intersects(self, other: "Room") -> bool:
        return not (
            self.x + self.w <= other.x
            or self.x >= other.x + other.w
            or self.y + self.h <= other.y
            or self.y >= other.y + other.h
        )


def carve_room(grid: List[List[str]], room: Room) -> None:
    for y in range(room.y, room.y + room.h):
        for x in range(room.x, room.x + room.w):
            grid[y][x] = "."


def carve_corridor(
    grid: List[List[str]],
    a: Tuple[int, int],
    b: Tuple[int, int],
    rng: random.Random,
) -> None:
    x1, y1 = a
    x2, y2 = b
    if rng.choice([True, False]):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            grid[y1][x] = "."
        for y in range(min(y1, y2), max(y1, y2) + 1):
            grid[y][x2] = "."
    else:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            grid[y][x1] = "."
        for x in range(min(x1, x2), max(x1, x2) + 1):
            grid[y2][x] = "."


def add_walls(grid: List[List[str]]) -> None:
    height = len(grid)
    width = len(grid[0])
    for y in range(height):
        for x in range(width):
            if grid[y][x] == ".":
                for ny in range(max(0, y - 1), min(height, y + 2)):
                    for nx in range(max(0, x - 1), min(width, x + 2)):
                        if grid[ny][nx] == " ":
                            grid[ny][nx] = "#"


def generate_dungeon(
    width: int,
    height: int,
    room_attempts: int,
    min_size: int,
    max_size: int,
    seed: int | None = None,
) -> List[List[str]]:
    rng = random.Random(seed)
    grid = [[" " for _ in range(width)] for _ in range(height)]
    rooms: List[Room] = []

    for _ in range(room_attempts):
        w = rng.randint(min_size, max_size)
        h = rng.randint(min_size, max_size)
        x = rng.randint(1, max(1, width - w - 2))
        y = rng.randint(1, max(1, height - h - 2))
        new_room = Room(x, y, w, h)
        if any(new_room.intersects(room) for room in rooms):
            continue
        carve_room(grid, new_room)
        if rooms:
            carve_corridor(grid, rooms[-1].center, new_room.center, rng)
        rooms.append(new_room)

    add_walls(grid)
    return grid


def render_grid(grid: List[List[str]]) -> str:
    return "\n".join("".join(row) for row in grid)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a random dungeon map.")
    parser.add_argument("--width", type=int, default=60, help="Map width.")
    parser.add_argument("--height", type=int, default=30, help="Map height.")
    parser.add_argument("--rooms", type=int, default=20, help="Room placement attempts.")
    parser.add_argument("--min-room", type=int, default=4, help="Minimum room size.")
    parser.add_argument("--max-room", type=int, default=9, help="Maximum room size.")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    grid = generate_dungeon(
        width=args.width,
        height=args.height,
        room_attempts=args.rooms,
        min_size=args.min_room,
        max_size=args.max_room,
        seed=args.seed,
    )
    print(render_grid(grid))


if __name__ == "__main__":
    main()
