
## Validation finding (2026-12-19)
- PVDAQ systems from pvoutput.org have self-reported capacity/tilt/azimuth. Batch validation on 7 systems gave implied system loss from -41% to +16% (median -6%). Negative values are physically impossible for clean panels, so the metadata is unreliable.
- DECISION: do NOT set default system losses from pvoutput.org systems. system_losses_pct stays a visible parameter (temporary default 14%, which already includes a 2% soiling allowance, so avoid double counting with dust loss).
- PRODUCT RULE: estimates must be calibrated per system from its own measured data, and shown to users as a range until calibrated.
- NEXT: validate physics on NREL research systems (well-documented specs, irradiance sensors), e.g. system 50.
