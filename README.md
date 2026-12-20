# UFO-Sightings-Dashboard
Interactive UFO sightings analysis and visualization using Python, Streamlit and Plotly.

## Run locally

Use Python 3.12 and run the following from the repository root.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The linked charts cover 60,630 US reports from [CORGIS UFO Sightings](https://corgis-edu.github.io/corgis/csv/ufo_sightings/). The data ends on May 8, 2014, so the final year is incomplete. Report counts reflect reporting activity and are not population-adjusted.

The compressed extract replaces descriptions with row IDs. The hotspot explorer compares states and time bands by volume, within-state share and median duration. Set STUDENT_LABEL only if the label is suitable for public display.
