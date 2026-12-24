# How the results were checked

The planet positions, nakshatras, padas and Lagna were compared with an independent
Vedic astrology program.

## Compared with another program

- Reference: AstroSage (Kundli), sidereal, Lahiri ayanamsa, mean node
- Charts compared: 5
- What was compared: Lagna, the sign of each planet, nakshatra, pada, and retrograde marks
- Result: signs, nakshatras, padas and retrograde marks matched in every chart
- Degrees: within a few arcminutes (in the one chart compared line by line, the largest
  difference was about 1.7 arcminutes). Small differences are normal between programs.
- Cases covered: five charts in total, including two born before 1990 and three later births,
  with different rising signs (including Leo and Capricorn)

## Checked by automated tests (not against AstroSage)

- Timezone conversion, including India's wartime clocks in 1943 (+6:30), normal India time,
  and London summer and winter time
- Unknown birth time: no Lagna or houses are shown, and planets that change sign during
  the day are marked
- The web service uses the same Lahiri setting as the calculation code

No personal birth details are published here. The tests use made-up births.

<<<<<<< Updated upstream
Last compared: 14.12.2026 & december 14 
Code version checked: 0501cde

