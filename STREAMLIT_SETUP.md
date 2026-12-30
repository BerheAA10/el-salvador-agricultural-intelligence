# Streamlit companion — El Salvador AgriGeoInt

This add-on reuses the approved 70-figure public portfolio. The existing GitHub Pages dashboard stays unchanged. All Streamlit charts are native Python/Altair with Streamlit widgets, using the same supplied selected records in docs/data.js. No private datasets or manuscript-reserved static regression figures are added.

## Add files to the existing cloned repository

Extract the add-on ZIP. Copy its **contents**, including the .streamlit and tests folders, to the root of the existing cloned repository (the same folder containing docs/ and README.md). Merge the tests folders; do not remove check_dashboard.cjs. Do not upload the ZIP file or a second copy of docs/.

Expected structure:

    streamlit_app.py
    portfolio_data.py
    requirements.txt
    STREAMLIT_SETUP.md
    .streamlit/config.toml
    tests/test_streamlit_data.py
    docs/index.html
    docs/data.js
    docs/figures.js
    docs/assets/...
    README.md

Return to GitHub Desktop. Verify only these six new files are detected. Commit with the summary "Add native Streamlit portfolio", then Push origin.

## Deploy on Streamlit Community Cloud

Sign into https://share.streamlit.io using your Streamlit account (berheaa). Connect or authorize the GitHub account BerheAA10 when prompted. Select Create app, then the option to deploy an existing application.

- Repository: BerheAA10/el-salvador-agricultural-intelligence
- Branch: main
- Main file path: streamlit_app.py
- Optional custom subdomain: el-salvador-agrogeoai (subject to availability)
- Python 3.12, if asked.

Deploy and let Community Cloud install requirements.txt. The app's actual URL is assigned by Streamlit; it may differ from the suggested subdomain.

There are no required secrets, API keys or database services. Do not connect the private research repository.

## Local checks (optional)

From the repository root:

    python -m unittest discover -s tests -p "test_streamlit_data.py" -v
    python -m pip install -r requirements.txt
    python -m streamlit run streamlit_app.py

All six data calculation and protection checks can run without Streamlit. The app has been syntax-checked; a live Streamlit browser/runtime test remains to be performed after dependencies are installed on the deployment platform.

## Interpretation

The annual and spatial values are historical model outputs. The satellite comparison remains by individual cultivar, not a cultivar-averaged regression. Crop-area and annual landscape volume allocations show only the five study crops; withheld depth, ratio, and water-productivity rankings remain excluded. Figures preserve the original image bytes and apply the same audience-facing cultivar-label overlays. The full research archive remains separate.
