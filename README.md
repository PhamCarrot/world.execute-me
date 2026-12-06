# world.execute(me); · Vietnamese terminal

My favourite song project: a terminal performance of **world.execute(me);** where an AI runs its own world line by
line, in time with the song.

![Welcome screen](screenshot.png)

- **Song:** world.execute(me);
- **Artist:** Mili
- **Vietnamese subtitles:** [world.execute(me); // Mili 【Vietsub】](https://www.youtube.com/watch?v=_1UUcgSP-Io) by Ngô Bắp
- **Original terminal idea:** [Kritzkingvoid/Execute.SingAlone-Me-](https://github.com/Kritzkingvoid/Execute.SingAlone-Me-)

## Run

```powershell
python -m pip install -r requirements.txt
python world_execute_me_v2.py
```

Type `run world.exec` at the prompt. Best in Windows Terminal, at least 100 × 30.

The timed Vietnamese lyrics are included in `lyrics.vi.json` alongside the soundtrack.
For sound, make sure `ffplay` is on your `PATH`.
Add `--no-audio` to run silently.
