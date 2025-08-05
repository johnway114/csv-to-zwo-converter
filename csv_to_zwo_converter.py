#!/usr/bin/env python3
"""
Convert CSV training schedule to ZWO (Zwift Workout) files.
ZWO files are simple XML and work great with intervals.icu.
"""

import csv
import os
import re
from datetime import datetime
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom import minidom

def parse_distance_from_steps(steps_text):
    """Extract total distance in km from the Steps column."""
    if not steps_text:
        return 5.0
    
    distance_match = re.search(r'(\d+\.?\d*)km', steps_text)
    if distance_match:
        return float(distance_match.group(1))
    
    return 5.0

def parse_pace_from_steps(steps_text):
    """Extract pace information from Steps column (returns seconds per km as integer)."""
    if not steps_text:
        return 390  # Default pace (6:30 min/km)
    
    # Look for pace patterns like "6:45-7:05 min/km", "5:25-5:35"
    pace_matches = re.findall(r'(\d+):(\d+)[-–](\d+):(\d+)', steps_text)
    if pace_matches:
        min1, sec1, min2, sec2 = pace_matches[0]
        pace1 = int(min1) * 60 + int(sec1)
        pace2 = int(min2) * 60 + int(sec2)
        return (pace1 + pace2) // 2
    
    # Single pace pattern like "5:35"
    single_pace = re.search(r'(\d+):(\d+)', steps_text)
    if single_pace:
        min_val, sec_val = single_pace.groups()
        return int(min_val) * 60 + int(sec_val)
    
    return 390  # Default pace (6:30 min/km)

def create_zwo_file(date_str, title, description, steps, output_dir):
    """Create a ZWO workout file for a running session."""
    
    try:
        workout_date = datetime.strptime(date_str, '%m/%d/%Y')
    except ValueError:
        print(f"Invalid date format: {date_str}")
        return None
    
    distance_km = parse_distance_from_steps(steps)
    pace_seconds_per_km = parse_pace_from_steps(steps)
    duration_minutes = int(distance_km * pace_seconds_per_km / 60)
    
    # Generate filename
    safe_title = re.sub(r'[^\w\s-]', '', title).strip()
    safe_title = re.sub(r'[-\s]+', '_', safe_title)
    filename = f"{workout_date.strftime('%Y-%m-%d')}_{safe_title}.zwo"
    filepath = os.path.join(output_dir, filename)
    
    try:
        # Create ZWO structure
        workout_file = Element('workout_file')
        
        # Author and metadata
        author = SubElement(workout_file, 'author')
        author.text = 'CSV to ZWO Converter'
        
        name = SubElement(workout_file, 'name')
        name.text = title
        
        description_elem = SubElement(workout_file, 'description')
        description_elem.text = f"{description}\n\nDistance: {distance_km:.1f}km\nPace: {pace_seconds_per_km//60}:{pace_seconds_per_km%60:02d} min/km\nDetails: {steps}"
        
        sporttype = SubElement(workout_file, 'sporttype')
        sporttype.text = 'run'
        
        # Tags
        tags = SubElement(workout_file, 'tags')
        tag1 = SubElement(tags, 'tag')
        tag1.set('name', 'RUNNING')
        tag2 = SubElement(tags, 'tag')
        tag2.set('name', 'TRAINING_PLAN')
        
        # Workout structure
        workout = SubElement(workout_file, 'workout')
        
        # Determine workout type and create appropriate intervals
        if 'easy' in title.lower() or 'recovery' in description.lower():
            # Easy run - single steady block
            steady_state = SubElement(workout, 'SteadyState')
            steady_state.set('Duration', str(duration_minutes * 60))  # seconds
            steady_state.set('Power', '0.70')  # 70% effort for easy runs
            steady_state.set('pace', str(pace_seconds_per_km))
            
        elif 'tempo' in title.lower() or 'tempo' in description.lower():
            # Tempo run - warm up, tempo block, cool down
            # Warm up (15% of total time)
            warmup_time = max(300, int(duration_minutes * 60 * 0.15))
            warmup = SubElement(workout, 'Warmup')
            warmup.set('Duration', str(warmup_time))
            warmup.set('PowerLow', '0.60')
            warmup.set('PowerHigh', '0.75')
            
            # Tempo block (70% of total time)
            tempo_time = int(duration_minutes * 60 * 0.70)
            tempo = SubElement(workout, 'SteadyState')
            tempo.set('Duration', str(tempo_time))
            tempo.set('Power', '0.85')  # Tempo effort
            tempo.set('pace', str(pace_seconds_per_km))
            
            # Cool down (15% of total time)
            cooldown_time = duration_minutes * 60 - warmup_time - tempo_time
            cooldown = SubElement(workout, 'Cooldown')
            cooldown.set('Duration', str(cooldown_time))
            cooldown.set('PowerLow', '0.75')
            cooldown.set('PowerHigh', '0.60')
            
        elif 'interval' in title.lower() or 'repeat' in title.lower():
            # Interval workout - warm up, intervals, cool down
            # Warm up
            warmup = SubElement(workout, 'Warmup')
            warmup.set('Duration', '600')  # 10 minutes
            warmup.set('PowerLow', '0.60')
            warmup.set('PowerHigh', '0.75')
            
            # Create intervals (simplified - could parse more detail from steps)
            interval_time = max(60, (duration_minutes * 60 - 1200) // 8)  # Rough estimate
            for i in range(4):  # 4 intervals
                # Work interval
                interval = SubElement(workout, 'SteadyState')
                interval.set('Duration', str(interval_time))
                interval.set('Power', '0.95')  # High intensity
                
                # Recovery interval
                if i < 3:  # No recovery after last interval
                    recovery = SubElement(workout, 'SteadyState')
                    recovery.set('Duration', str(interval_time // 2))
                    recovery.set('Power', '0.65')  # Recovery
            
            # Cool down
            cooldown = SubElement(workout, 'Cooldown')
            cooldown.set('Duration', '600')  # 10 minutes
            cooldown.set('PowerLow', '0.75')
            cooldown.set('PowerHigh', '0.60')
            
        elif 'long' in title.lower():
            # Long run - extended steady effort
            steady_state = SubElement(workout, 'SteadyState')
            steady_state.set('Duration', str(duration_minutes * 60))
            steady_state.set('Power', '0.75')  # Moderate effort for long runs
            steady_state.set('pace', str(pace_seconds_per_km))
            
        else:
            # Default: steady run
            steady_state = SubElement(workout, 'SteadyState')
            steady_state.set('Duration', str(duration_minutes * 60))
            steady_state.set('Power', '0.75')  # Moderate effort
            steady_state.set('pace', str(pace_seconds_per_km))
        
        # Write ZWO file
        rough_string = tostring(workout_file, 'unicode')
        reparsed = minidom.parseString(rough_string)
        pretty_xml = reparsed.toprettyxml(indent="  ")
        
        # Remove empty lines
        pretty_xml = '\n'.join([line for line in pretty_xml.split('\n') if line.strip()])
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(pretty_xml)
        
        print(f"Created ZWO file: {filename}")
        print(f"  Distance: {distance_km:.1f}km")
        print(f"  Pace: {pace_seconds_per_km//60}:{pace_seconds_per_km%60:02d} min/km")
        print(f"  Duration: ~{duration_minutes} minutes")
        return filepath
        
    except Exception as e:
        print(f"Error creating {filename}: {e}")
        import traceback
        traceback.print_exc()
        return None

def convert_csv_to_zwo(csv_file, output_dir='zwo_workouts'):
    """Convert CSV to ZWO workout files."""
    
    os.makedirs(output_dir, exist_ok=True)
    created_files = []
    
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            activity = row.get('Activity', '').strip()
            
            if activity.lower() == 'run':
                date_str = row.get('Date', '')
                title = row.get('Title', '')
                description = row.get('Description', '')
                steps = row.get('Steps', '')
                
                filepath = create_zwo_file(date_str, title, description, steps, output_dir)
                if filepath:
                    created_files.append(filepath)
    
    print(f"\nCreated {len(created_files)} ZWO workout files in '{output_dir}' directory.")
    print("These ZWO files can be:")
    print("1. Uploaded directly to intervals.icu")
    print("2. Used in Zwift for structured workouts")
    print("3. Imported into most training platforms")
    print(f"\nTo upload: Go to intervals.icu → Workouts → Import → Select .zwo files")
    return created_files

if __name__ == "__main__":
    csv_file = "training_schedule.csv"
    if os.path.exists(csv_file):
        convert_csv_to_zwo(csv_file)
    else:
        print(f"Error: {csv_file} not found!")