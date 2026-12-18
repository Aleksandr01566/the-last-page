"""Shot timeline helpers for deterministic multi-shot films."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Shot:
    name: str
    start: int
    duration: int
    builder: object
    @property
    def end(self): return self.start+self.duration
class Timeline:
    def __init__(self,fps=24): self.fps=fps; self.shots=[]
    def add(self,name,duration,builder):
        if duration<=0: raise ValueError("Shot duration must be positive")
        start=self.shots[-1].end if self.shots else 0
        self.shots.append(Shot(name,start,int(duration),builder)); return self
    @property
    def frames(self): return self.shots[-1].end if self.shots else 0
    @property
    def seconds(self): return self.frames/self.fps
    def locate(self,frame):
        if frame<0 or frame>=self.frames: raise IndexError("Frame outside timeline")
        for shot in self.shots:
            if shot.start<=frame<shot.end: return shot,frame-shot.start
        raise RuntimeError("Timeline has a gap")
