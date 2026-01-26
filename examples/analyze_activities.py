#!/usr/bin/env python3
"""Analyze activity summary data from converted Apple Health export."""

import pandas as pd
from pathlib import Path


def main():
    """Analyze activity summary data."""

    activity_file = Path('converted_data/raw/csv/activity_summaries.csv')

    if not activity_file.exists():
        print("Error: Activity summary data not found.")
        print("Please run the converter first.")
        return

    print("=== Activity Summary Analysis ===\n")
    print("Loading data...")

    # Load activity data
    activities = pd.read_csv(activity_file)

    # Convert dates
    activities['date'] = pd.to_datetime(activities['date_components'])

    # Convert numeric values
    numeric_cols = [
        'active_energy_burned', 'active_energy_burned_goal',
        'apple_exercise_time', 'apple_exercise_time_goal',
        'apple_stand_hours', 'apple_stand_hours_goal'
    ]
    
    for col in numeric_cols:
        if col in activities.columns:
            activities[col] = pd.to_numeric(activities[col], errors='coerce')

    print(f"Total days: {len(activities):,}")
    print(f"Date range: {activities['date'].min().date()} to {activities['date'].max().date()}")
    print()

    # Calculate ring completion rates
    print("=== Activity Rings Completion ===")
    
    if 'active_energy_burned' in activities.columns and 'active_energy_burned_goal' in activities.columns:
        activities['move_percentage'] = (activities['active_energy_burned'] / activities['active_energy_burned_goal'] * 100)
        move_complete = (activities['move_percentage'] >= 100).sum()
        print(f"Move Ring: {move_complete} / {len(activities)} days ({move_complete/len(activities)*100:.1f}%)")
        print(f"  Average: {activities['move_percentage'].mean():.1f}% of goal")
    
    if 'apple_exercise_time' in activities.columns and 'apple_exercise_time_goal' in activities.columns:
        activities['exercise_percentage'] = (activities['apple_exercise_time'] / activities['apple_exercise_time_goal'] * 100)
        exercise_complete = (activities['exercise_percentage'] >= 100).sum()
        print(f"Exercise Ring: {exercise_complete} / {len(activities)} days ({exercise_complete/len(activities)*100:.1f}%)")
        print(f"  Average: {activities['exercise_percentage'].mean():.1f}% of goal")
    
    if 'apple_stand_hours' in activities.columns and 'apple_stand_hours_goal' in activities.columns:
        activities['stand_percentage'] = (activities['apple_stand_hours'] / activities['apple_stand_hours_goal'] * 100)
        stand_complete = (activities['stand_percentage'] >= 100).sum()
        print(f"Stand Ring: {stand_complete} / {len(activities)} days ({stand_complete/len(activities)*100:.1f}%)")
        print(f"  Average: {activities['stand_percentage'].mean():.1f}% of goal")
    
    # Perfect days (all three rings closed)
    if all(col in activities.columns for col in ['move_percentage', 'exercise_percentage', 'stand_percentage']):
        perfect_days = ((activities['move_percentage'] >= 100) & 
                       (activities['exercise_percentage'] >= 100) & 
                       (activities['stand_percentage'] >= 100)).sum()
        print(f"\nPerfect Days (all rings closed): {perfect_days} ({perfect_days/len(activities)*100:.1f}%)")
    
    print()

    # By year
    print("=== By Year ===")
    activities['year'] = activities['date'].dt.year
    
    print("Year   Days   Move%   Exercise%   Stand%")
    print("-" * 45)
    for year in sorted(activities['year'].unique()):
        year_data = activities[activities['year'] == year]
        count = len(year_data)
        move_pct = (year_data['move_percentage'] >= 100).sum() / count * 100
        exercise_pct = (year_data['exercise_percentage'] >= 100).sum() / count * 100
        stand_pct = (year_data['stand_percentage'] >= 100).sum() / count * 100
        print(f"{year}   {count:>4}   {move_pct:>5.1f}   {exercise_pct:>9.1f}   {stand_pct:>7.1f}")
    
    print()

    # Recent activity
    print("=== Last 30 Days ===")
    recent = activities.nlargest(30, 'date')
    
    move_complete_30 = (recent['move_percentage'] >= 100).sum()
    exercise_complete_30 = (recent['exercise_percentage'] >= 100).sum()
    stand_complete_30 = (recent['stand_percentage'] >= 100).sum()
    
    print(f"Move Ring: {move_complete_30}/30 days")
    print(f"Exercise Ring: {exercise_complete_30}/30 days")
    print(f"Stand Ring: {stand_complete_30}/30 days")
    print(f"Average Move: {recent['active_energy_burned'].mean():.0f} kcal")
    print(f"Average Exercise: {recent['apple_exercise_time'].mean():.0f} minutes")
    print(f"Average Stand Hours: {recent['apple_stand_hours'].mean():.0f} hours")

    print("\n✓ Analysis complete!")


if __name__ == '__main__':
    main()
