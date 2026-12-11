# Rejected script (did not pass the format check)

## Errors

- Line 1 has no HOST_A:/HOST_B: prefix: '**HOST_A:** Welcome to the show!'
- Line 2 has no HOST_A:/HOST_B: prefix: 'Host B: Thanks.'
- Line 3 has no HOST_A:/HOST_B: prefix: 'Narrator: (music plays)'
- Both hosts must speak; found only: ['HOST_A'].
- Only 4 lines; expected at least 8.
- Missing the grounding moment: no HOST_A line contains "the article doesn't say".

## Raw model output

```
**HOST_A:** Welcome to the show!
Host B: Thanks.
Narrator: (music plays)
HOST_A: World Mechanics raised $30 million.
```
