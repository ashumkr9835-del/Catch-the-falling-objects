# PS No. 40 - Catch the Falling Objects

A Python 3 game built with Pygame.

## Install
```bash
python3 -m pip install -r requirements.txt
```

## Run
```bash
python3 one.py
```

## Controls
- Hold Left Arrow: smoothly move the basket left by 10 pixels per frame.
- Hold Right Arrow: smoothly move the basket right by 10 pixels per frame.
- Other keys (including UP): ignored.

## Assignment settings
- Window: 500 x 600 pixels.
- Basket: 80 x 20 pixels at y=560.
- Falling object: 20 x 20 pixels.
- Object falls 5 pixels per frame.
- Basket moves 10 pixels per frame while one direction key is held.
- Start with 3 lives.
- Catch: score increases by 1.
- Miss: lose 1 life.
- At 0 lives, show GAME OVER and the final score.

## Test cases
Run the deterministic test suite:
```bash
python3 one.py --self-test
```
It checks normal catch, left/right boundaries, ignored invalid key, missed object,
life reduction, and game over with the score preserved.
