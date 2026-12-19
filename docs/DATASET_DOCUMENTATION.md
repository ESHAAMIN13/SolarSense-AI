# Dataset Documentation

Every dataset used in this project must have a row here before it is used.

| Dataset | Source | Content | Licence / terms | Commercial use? | Status |
|---|---|---|---|---|---|
| PVOD v1.0 | github.com/yaotc/PVODataset (doi 10.11922/sciencedb.01094) | 10 PV stations in Hebei, China, 1 year, 15-min interval, weather forecast + local measurements + power | Code is MIT. Data: "scientific research purposes only" | NO, unless the authors give written permission | Prototype/learning only. Main data not downloaded yet |
| Solar panel dust images | To be researched (Kaggle etc.) | To be decided | To be verified | To be verified | Not started |

| NREL PVDAQ Public Datasets | https://data.openei.org/submissions/4568 (doi 10.25984/1846021) | Many PV sites, measured system power, some with irradiance/temperature/wind sensors | CC BY 4.0 (attribution required) | Yes, with attribution (re-check licence per file before use) | Planned for pvlib validation |
| DKASC Alice Springs / Yulara | dkasolarcentre.com.au | Measured PV output, desert climate, many arrays | Free open access, copyright DKA, must acknowledge source and show their disclaimer; 250,000+ cells need owners' terms | Not stated clearly: confirm with owners before production use | Validation only, not for training |
| Own home system (Rahim Yar Khan) | Owner's inverter, manual readings | Daily kWh | Owner's own data | Yes | Optional, started later |
