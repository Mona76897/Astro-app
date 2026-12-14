# Astro

An honest Vedic (sidereal) birth chart for the web, in English and Tamil.

- Planet positions, Lagna, Whole Sign houses, nakshatra and pada, Vimshottari-ready lords
- Lahiri ayanamsa, mean node for Rahu (Ketu opposite)
- Says plainly when something can't be known (for example, no Lagna without a birth time)
- A tool for reflection, not a prediction of anyone's future
- Does not store birth details

## Run it

From the `engine` folder:

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Run the tests with `python -m pytest -v`.

## Accuracy

See `VERIFIED.md` for how the results were checked against other software.

## Privacy

Birth details are used to calculate the chart and are not saved. The place name a visitor
searches for is sent to OpenStreetMap (Nominatim) to find its coordinates.

## Licence

This project is licensed under the GNU Affero General Public License v3.0 (see `LICENSE`).

It uses the Swiss Ephemeris by Astrodienst AG (Dieter Koch and Alois Treindl) under the
AGPL option of its dual licence. The Swiss Ephemeris is also available under a commercial
Professional License from Astrodienst: https://www.astro.com/swisseph/
