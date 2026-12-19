# Dataset Documentation

Every dataset used in this project must have a row here before it is used.

| Dataset | Source | Content | Licence / terms | Commercial use? | Status |
|---|---|---|---|---|---|
| PVOD v1.0 | github.com/yaotc/PVODataset (doi 10.11922/sciencedb.01094) | 10 PV stations in Hebei, China, 1 year, 15-min interval, weather forecast + local measurements + power | Code is MIT. Data: "scientific research purposes only" | NO, unless the authors give written permission | Prototype/learning only. Main data not downloaded yet |
| Solar panel dust images | To be researched (Kaggle etc.) | To be decided | To be verified | To be verified | Not started |

| NREL PVDAQ Public Datasets | https://data.openei.org/submissions/4568 (doi 10.25984/1846021) | Many PV sites, measured system power, some with irradiance/temperature/wind sensors | CC BY 4.0 (attribution required) | Yes, with attribution (re-check licence per file before use) | Planned for pvlib validation |
| DKASC Alice Springs / Yulara | dkasolarcentre.com.au | Measured PV output, desert climate, many arrays | Free open access, copyright DKA, must acknowledge source and show their disclaimer; 250,000+ cells need owners' terms | Not stated clearly: confirm with owners before production use | Validation only, not for training |
| Own home system (Rahim Yar Khan) | Owner's inverter, manual readings | Daily kWh | Owner's own data | Yes | Optional, started later |

## Solar panel image datasets (scanner research, 2026-12-20)

| Dataset | Content | Stated licence | Commercial-use verdict | Notes |
|---|---|---|---|---|
| Kaggle "Solar Panel dust detection" (hemanthsai7) | 1,493 clean + 1,069 dusty images, scraped from the internet | CC0 (uploader's label) | UNSAFE for production: scraped images, rights of original owners unknown | Prototype only |
| SolNet dataset (Bangladesh) | 1,130 clean + 1,101 dirty images, various regions of Bangladesh | Paper CC BY 4.0; dataset licence NOT verified | Unverified | Closest climate to Pakistan; find the dataset location and its own licence |
| Aerial soiling dataset (ia-cobotics.com/Soiling-dataset) | about 300 UAV RGB images, dust and bird droppings, with boxes | Paper CC BY 4.0; dataset licence NOT verified | Unverified | Drone images, small |

Findings:
- All public datasets have binary labels (clean/dusty), no dust level and no matching power measurements.
- Dust level and its power loss must come from our own data: photos of real panels taken together with measured daily kWh, before and after cleaning.
- Only datasets with a clear commercial-use licence may be used for the production model.
