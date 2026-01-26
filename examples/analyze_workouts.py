#!/usr/bin/env python3
"""Analyze workout data from converted Apple Health export."""

import pandas as pd
from pathlib import Path
from datetime import datetime


def main():
    """Analyze workout data."""

    workout_file = Path('converted_data/raw/csv/workouts.csv')

    if not workout_file.exists():
        print("Error: Workout data not found.")
        print("Please run the converter first.")
        return

    print("=== Workout Analysis ===\n")
    print("Loading data...")

    # Load workout data
    workouts = pd.read_csv(workout_file)

    # Convert dates
    workouts['start_date'] = pd.to_datetime(workouts['start_date'])
    workouts['end_date'] = pd.to_datetime(workouts['end_date'])

    # Convert numeric values
    workouts['duration'] = pd.to_numeric(workouts['duration'], errors='coerce')
    workouts['total_distance'] = pd.to_numeric(workouts['total_distance'], errors='coerce')
    workouts['total_energy_burned'] = pd.to_numeric(workouts['total_energy_burned'], errors='coerce')

    print(f"Total workouts: {len(workouts):,}")
    print(f"Date range: {workouts['start_date'].min().date()} to {workouts['start_date'].max().date()}")
    print()

    # Workout types
    print("=== Workout Types ===")
    workout_types = workouts['workout_activity_type'].value_counts()
    for workout_type, count in workout_types.items():
        # Clean up type name
        clean_type = workout_type.replace('HKWorkoutActivityType', '')
        print(f"{clean_type:<30} {count:>5} workouts")
    print()

    # Overall statistics
    print("=== Overall Statistics ===")
    total_duration_hours = workouts['duration'].sum() / 60
    total_distance_km = workouts['total_distance'].sum()
    total_energy_kcal = workouts['total_energy_burned'].sum()

    print(f"Total duration: {total_duration_hours:.1f} hours")
    print(f"Total distance: {total_distance_km:.1f} km")
    print(f"Total energy burned: {total_energy_kcal:.0f} kcal")
    print(f"Average duration: {workouts['duration'].mean():.1f} minutes")
    print(f"Average energy: {workouts['total_energy_burned'].mean():.0f} kcal per workout")
    print()

    # By year
    print("=== By Year ===")
    workouts['year'] = workouts['start_date'].dt.year
    yearly_stats = workouts.groupby('year').agg({
        'duration': ['count', 'sum'],
        'total_energy_burned': 'sum'
    })
    
    print("Year   Workouts   Hours    Energy (kcal)")
    print("-" * 45)
    for year in sorted(workouts['year'].unique()):
        year_data = workouts[workouts['year'] == year]
        count = len(year_data)
        hours = year_data['duration'].sum() / 60
        energy = year_data['total_energy_burned'].sum()
        print(f"{year}   {count:>8}   {hours:>6.1f}   {energy:>12,.0f}")
    print()

    # Top workout types with details
    print("=== Top 5 Workout Types (Details) ===")
    top_types = workout_types.head(5).index

    for workout_type in top_types:
        type_data = workouts[workouts['workout_activity_type'] == workout_type]
        clean_type = workout_type.replace('HKWorkoutActivityType', '')
        
        print(f"\n{clean_type}:")
        print(f"  Count: {len(type_data)} workouts")
        print(f"  Total duration: {type_data['duration'].sum() / 60:.1f} hours")
        print(f"  Avg duration: {type_data['duration'].mean():.1f} minutes")
        
        if type_data['total_distance'].notna().any():
            avg_dist = type_data['total_distance'].mean()
            if avg_dist > 0:
                print(f"  Avg distance: {avg_dist:.2f} km")
        
        if type_data['total_energy_burned'].notna().any():
            avg_energy = type_data['total_energy_burned'].mean()
            print(f"  Avg energy: {avg_energy:.0f} kcal")

    # Recent workouts
    print("\n=== Last 10 Workouts ===")
    recent = workouts.nlargest(10, 'start_date')[['start_date', 'workout_activity_type', 'duration', 'total_energy_burned']]
    
    for idx, row in recent.iterrows():
        workout_type = row['workout_activity_type'].replace('HKWorkoutActivityType', '')
        date = row['start_date'].strftime('%Y-%m-%d')
        duration = row['duration']
        energy = row['total_energy_burned']
        print(f"{date}  {workout_type:<20}  {duration:>5.0f} min  {energy:>5.0f} kcal")

    print("\n✓ Analysis complete!")


if __name__ == '__main__':
    main()
