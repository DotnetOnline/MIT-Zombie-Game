#!/usr/bin/env python3
"""
Test script to verify accuracy tracking functionality
"""

import os
import tkinter as tk
from endpoints.data_parser import DataParser
from gameplay.scorekeeper import ScoreKeeper
from endpoints.inference_interface import InferInterface

def test_accuracy_tracking():
    """Test accuracy tracking without GUI"""
    
    print("🧪 Testing accuracy tracking...")
    
    # Setup
    data_parser = DataParser('data')
    scorekeeper = ScoreKeeper(shift_len=10, capacity=10)
    
    root = tk.Tk()
    root.withdraw()  # Hide the window
    
    # Create inference interface without display
    simon = InferInterface(
        root=root, 
        w=800, 
        h=600, 
        data_parser=data_parser, 
        scorekeeper=scorekeeper, 
        display=False,  # No GUI
        use_cnn_ppo=True
    )
    
    # Track accuracy manually
    correct_actions = 0
    total_actions = 0
    
    print("🎯 Running 20 test actions...")
    
    for step in range(20):
        if len(simon.data_parser.unvisited) == 0:
            simon.data_parser.reset()
            simon.scorekeeper.reset()
            print("🔄 Reset environment")
        
        humanoid = data_parser.get_random()
        action = simon.act(humanoid)
        total_actions += 1
        
        # Check if action was correct
        if simon.scorekeeper.logger and len(simon.scorekeeper.logger) > 0:
            last_action = simon.scorekeeper.logger[-1]
            if last_action.get('correct_action', False):
                correct_actions += 1
        
        # Show progress every 5 steps
        if (step + 1) % 5 == 0:
            accuracy = (correct_actions / total_actions) * 100
            print(f"📊 Step {step + 1} | Accuracy: {correct_actions}/{total_actions} = {accuracy:.1f}%")
    
    # Final accuracy
    final_accuracy = (correct_actions / total_actions) * 100 if total_actions > 0 else 0
    print(f"\n🎉 Final Results:")
    print(f"📊 Overall Accuracy: {correct_actions}/{total_actions} = {final_accuracy:.1f}%")
    
    # Detailed breakdown
    if simon.scorekeeper.logger:
        breakdown = {}
        for log_entry in simon.scorekeeper.logger:
            humanoid_type = log_entry.get('humanoid_class', 'unknown')
            action = log_entry.get('action', 'unknown')
            correct = log_entry.get('correct_action', False)
            
            if humanoid_type not in breakdown:
                breakdown[humanoid_type] = {'correct': 0, 'total': 0, 'actions': {}}
            
            breakdown[humanoid_type]['total'] += 1
            if correct:
                breakdown[humanoid_type]['correct'] += 1
            
            if action not in breakdown[humanoid_type]['actions']:
                breakdown[humanoid_type]['actions'][action] = 0
            breakdown[humanoid_type]['actions'][action] += 1
        
        print("📈 Detailed Breakdown:")
        for humanoid_type, stats in breakdown.items():
            type_accuracy = (stats['correct'] / stats['total']) * 100 if stats['total'] > 0 else 0
            print(f"   {humanoid_type}: {stats['correct']}/{stats['total']} = {type_accuracy:.1f}%")
            print(f"     Actions: {dict(stats['actions'])}")
    
    root.destroy()
    return final_accuracy

if __name__ == "__main__":
    accuracy = test_accuracy_tracking()
    print(f"\n✅ Accuracy tracking test completed! Final accuracy: {accuracy:.1f}%") 