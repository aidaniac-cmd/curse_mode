"""Synthesize original Cursefall celestial effects; no third-party game audio is used."""
from pathlib import Path
import math, random, struct, wave

OUT=Path(__file__).resolve().parents[1]/"resource_pack"/"sounds"/"cursefall"
OUT.mkdir(parents=True,exist_ok=True); RATE=44100
def write(name,duration,fn,rate=RATE,gain=.82):
    with wave.open(str(OUT/f"{name}.wav"),"wb") as f:
        f.setparams((1,2,rate,int(rate*duration),"NONE","not compressed"))
        data=[]
        for i in range(int(rate*duration)):
            t=i/rate;v=max(-1,min(1,fn(t,duration)*gain));data.append(struct.pack("<h",int(v*32767)))
        f.writeframes(b"".join(data))
def env(t,d,a=.03):return min(1,t/a)*max(0,(d-t)/max(.05,d*.3))
r=random.Random(7319)
write("celestial_laser",.34,lambda t,d:env(t,d)*(.48*math.sin(2*math.pi*(1250+1900*t)*t)+.22*math.sin(2*math.pi*2450*t)))
write("astraeus_charge",1.25,lambda t,d:env(t,d,.15)*(.35*math.sin(2*math.pi*(90+260*t)*t)+.25*math.sin(2*math.pi*(180+520*t)*t)))
write("celestial_impact",.85,lambda t,d:env(t,d,.01)*(.55*math.sin(2*math.pi*(72-35*t)*t)+.28*(r.random()*2-1)*math.exp(-5*t)))
write("planet_fall",2.1,lambda t,d:env(t,d,.08)*(.35*math.sin(2*math.pi*(340-125*t)*t)+.18*math.sin(2*math.pi*(690-220*t)*t)))
write("astraeus_convergence",1.8,lambda t,d:env(t,d,.12)*sum(.16*math.sin(2*math.pi*f*t) for f in (110,165,220,330)))
write("shield_break",.75,lambda t,d:env(t,d,.01)*(.35*(r.random()*2-1)+.35*math.sin(2*math.pi*(950-800*t)*t)))
write("helion_dash",.55,lambda t,d:env(t,d,.02)*(.35*math.sin(2*math.pi*(180+900*t)*t)+.2*(r.random()*2-1)))

print("Built seven original combat sound effects.")
