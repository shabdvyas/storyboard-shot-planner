"""Storyboard and shot-list planner for short videos."""
from dataclasses import dataclass, field

SHOT_GUIDE = {
    "extreme_wide": (5, "Establish location and scale"),
    "wide": (4, "Full subject with environment"),
    "medium": (3, "Waist-up, conversation standard"),
    "close_up": (2, "Face or detail, emotion"),
    "extreme_close_up": (2, "Eyes/hands, high impact"),
    "over_shoulder": (3, "Dialogue perspective"),
    "aerial": (6, "Drone establishing move"),
    "insert": (2, "Cutaway detail shot"),
}
MOVES = ["static", "pan", "tilt", "dolly_in", "dolly_out", "tracking",
         "handheld", "crane", "orbit"]

@dataclass
class Shot:
    scene: str
    shot_type: str
    description: str
    move: str = "static"
    lens_mm: int = 35
    duration: float = None

    def __post_init__(self):
        if self.shot_type not in SHOT_GUIDE:
            raise ValueError(f"Unknown shot type: {self.shot_type}")
        if self.move not in MOVES:
            raise ValueError(f"Unknown move: {self.move}")
        if self.duration is None:
            self.duration = SHOT_GUIDE[self.shot_type][0]

@dataclass
class Storyboard:
    title: str
    shots: list = field(default_factory=list)

    def add(self, *args, **kwargs):
        self.shots.append(Shot(*args, **kwargs))
        return self

    @property
    def runtime(self):
        return sum(s.duration for s in self.shots)

    def timeline(self):
        rows, clock = [], 0.0
        for i, shot in enumerate(self.shots, 1):
            rows.append((i, clock, clock + shot.duration, shot))
            clock += shot.duration
        return rows

    def scene_runtimes(self):
        totals = {}
        for shot in self.shots:
            totals[shot.scene] = totals.get(shot.scene, 0) + shot.duration
        return totals

    def shot_type_counts(self):
        counts = {}
        for shot in self.shots:
            counts[shot.shot_type] = counts.get(shot.shot_type, 0) + 1
        return counts

    def to_markdown(self):
        lines = [f"# {self.title} — shot list", "",
                 "| # | Time | Scene | Type | Move | Lens | Description |",
                 "|---|---|---|---|---|---|---|"]
        for i, start, end, shot in self.timeline():
            lines.append(
                f"| {i} | {fmt_time(start)}-{fmt_time(end)} | {shot.scene} "
                f"| {shot.shot_type} | {shot.move} | {shot.lens_mm}mm "
                f"| {shot.description} |")
        return "\n".join(lines)

def fmt_time(seconds):
    minutes, secs = divmod(int(seconds), 60)
    return f"{minutes:02d}:{secs:02d}"

def demo():
    board = Storyboard("AI Tools Reel")
    board.add("Hook", "close_up", "Creator looks at camera", "dolly_in", 50)
    board.add("Hook", "insert", "Phone screen with app", "static", 85)
    board.add("Demo", "medium", "Typing prompt at desk", "tracking", 35)
    board.add("Demo", "over_shoulder", "AI generates website", "static", 24)
    board.add("Demo", "close_up", "Reaction shot, impressed", "handheld", 50)
    board.add("Outro", "wide", "Studio wide with logo", "crane", 16)
    print(board.to_markdown())
    print(f"\nTotal runtime: {fmt_time(board.runtime)} "
          f"({board.runtime:.0f}s) across {len(board.shots)} shots")
    print("Scene runtimes:", board.scene_runtimes())
    print("Shot types used:", board.shot_type_counts())
    print("Average shot length:",
          round(board.runtime / len(board.shots), 1), "seconds")

if __name__ == "__main__":
    demo()
