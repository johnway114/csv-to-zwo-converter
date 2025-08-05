# CSV to ZWO Converter

Convert CSV training schedules to ZWO (Zwift Workout) files for use with intervals.icu, Zwift, and other training platforms.

## Features

- Converts running workouts from CSV format to ZWO XML files
- Automatically detects workout types (Easy, Tempo, Intervals, Long runs)
- Parses distance and pace information from workout descriptions
- Creates structured workouts with appropriate warmup, work intervals, and cooldown
- Compatible with intervals.icu, Zwift, and most training platforms

## CSV Format

Your CSV file should have the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| Date | Workout date | 07/19/2025 |
| Activity | Type of activity | Run |
| Title | Workout name | 5km Easy Run |
| Description | Brief description | Easy recovery run |
| Steps | Detailed workout instructions | 5km continuous at 6:45-7:05 min/km |

## Usage

1. Place your CSV file in the same directory as the script
2. Name it `training_schedule.csv` or modify the script to use your filename
3. Run the converter:

```bash
python3 csv_to_zwo_converter.py
```

The script will create a `zwo_workouts` directory containing all your ZWO files.

## Example CSV

```csv
Date,Activity,Title,Description,Steps
07/19/2025,Run,5km Easy Run,Easy recovery run,5km continuous at 6:45-7:05 min/km
07/21/2025,Run,Tempo Run,Tempo workout,6km: 1km warm-up at 7:00, 4km at 5:30, 1km cool-down at 7:00
07/23/2025,Run,400m Repeats,Speed intervals,5km: 1.5km warm-up, 6x400m at 4:40 with 200m jog recovery, 1km cool-down
```

## Workout Types

The converter automatically detects and structures different workout types:

- **Easy Runs**: Single steady-state block at 70% effort
- **Tempo Runs**: Warmup → Tempo block → Cooldown structure
- **Interval Workouts**: Warmup → Work/Recovery intervals → Cooldown
- **Long Runs**: Extended steady effort at 75% effort

## Pace Parsing

The script can parse various pace formats from the Steps column:

- Range format: `6:45-7:05 min/km`
- Single pace: `5:30 min/km`
- Multiple paces in workout descriptions

## Output

Each ZWO file includes:

- Proper XML structure for training platforms
- Workout metadata (name, description, tags)
- Structured intervals with power zones
- Distance and pace information

## Importing to Training Platforms

### intervals.icu
1. Go to intervals.icu → Workouts → Import
2. Select your .zwo files
3. Upload and sync to your calendar

### Zwift
1. Copy .zwo files to your Zwift workouts folder
2. Launch Zwift and find workouts in the custom workouts section

## Requirements

- Python 3.6+
- No additional dependencies (uses only standard library)

## License

MIT License - feel free to modify and distribute.