# Public Release Checklist

## Repository Safety

- [ ] Confirm no API keys are committed.
- [ ] Confirm no broker credentials are committed.
- [ ] Confirm no private file paths are committed.
- [ ] Confirm no private manuscript drafts are committed.
- [ ] Confirm no generated market-data output folders are committed.
- [ ] Confirm `outputs/` is ignored except `outputs/.gitkeep`.
- [ ] Confirm `sample_outputs/` contains only intentional public-safe examples.
- [ ] Confirm license is present.
- [ ] Confirm README is complete.

## Book/App Separation

- [ ] Confirm README clearly states the app is a separate free public project.
- [ ] Confirm README does not imply the app is bundled with the commercial book.
- [ ] Confirm repo docs avoid commercial book packaging language.
- [ ] Confirm the app is described as optional.
- [ ] Confirm users are told they may use their own charting tools, spreadsheets, notebooks, brokers, or analysis platforms.

## Data Source and Commercial Use

- [ ] Confirm README includes data source and commercial use notice.
- [ ] Confirm Yahoo/yfinance is described only as educational/demo/personal research connector.
- [ ] Confirm no claim is made that Yahoo data is licensed for commercial use.
- [ ] Confirm commercial users are told to remove or disable the Yahoo/yfinance-style connector.
- [ ] Confirm commercial users are told to use a licensed market-data provider.
- [ ] Confirm commercial deployments do not silently fall back to the Yahoo/yfinance-style demo connector.
- [ ] Confirm no Yahoo data is redistributed in the repo.
- [ ] Confirm appsettings examples contain no secrets.

## App Behavior

- [ ] Confirm the app launches.
- [ ] Confirm dropdown symbols appear.
- [ ] Confirm custom symbol input overrides the dropdown.
- [ ] Confirm a run creates a timestamped output folder.
- [ ] Confirm charts are generated as PNG files.
- [ ] Confirm tables are generated as CSV files.
- [ ] Confirm JSON decision summary is generated.
- [ ] Confirm markdown report is generated.
- [ ] Confirm no live broker execution code exists.
- [ ] Confirm no guaranteed-profit language exists.
