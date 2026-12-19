# Panel photo log: how to fill

Photos live in storage/panel_images/own_home/ (this folder is NOT committed to Git).
File name: YYYY-MM-DD_panelID_state.jpg  (example: 2026-12-22_P1_dusty.jpg)

Columns of ml/data_collection/own_panel_photos_log.csv:
- date, time: when the photo was taken
- image_file: exact file name
- panel_id: P1, P2, ...
- state: clean or dusty
- dust_level_guess: 0 clean, 1 light, 2 moderate, 3 heavy (your own eye estimate, subjective)
- days_since_cleaning: whole days since the last cleaning or heavy rain
- sky: sunny / partly / cloudy / hazy
- daily_kwh: that day's real generation from the inverter (leave empty if unknown)
- notes: anything unusual (rain, load shedding, shade, bird droppings)

Rules: only real values, never invented. Same camera distance and angle every time.
