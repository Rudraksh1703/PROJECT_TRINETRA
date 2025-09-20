# -*- coding: utf-8 -*-
"""
Deep Reinforcement Learning Module for Trinetra 2.0
Features:
- Daily learning from user interactions
- Reward-based learning system
- Performance tracking and visualization
- Daily learning reports with graphs
- Adaptive behavior improvement
"""

import os
import json
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import pickle
import random
from collections import deque
import threading
import time

class DRLAgent:
    def __init__(self, state_size=50, action_size=20, learning_rate=0.001):
        """Initialize the DRL Agent"""
        self.state_size = state_size
        self.action_size = action_size
        self.learning_rate = learning_rate
        
        # Learning parameters
        self.epsilon = 1.0  # Exploration rate
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.995
        self.gamma = 0.95  # Discount factor
        
        # Memory for experience replay
        self.memory = deque(maxlen=2000)
        self.batch_size = 32
        
        # Performance tracking
        self.daily_rewards = []
        self.daily_accuracy = []
        self.daily_interactions = []
        self.learning_history = []
        
        # Create learning report folder
        self.report_folder = "Trinetra_Daily_Learning_Report"
        self.ensure_report_folder()
        
        # Load existing learning data
        self.load_learning_data()
        
        # Initialize Q-table (simplified DRL implementation)
        self.q_table = {}
        
        # Learning categories and their weights
        self.learning_categories = {
            'emotion_detection': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'object_recognition': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'voice_commands': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'performance_analysis': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'recommendations': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'ai_chat': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'math_solving': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0}
        }
    
    def ensure_report_folder(self):
        """Create the daily learning report folder if it doesn't exist"""
        if not os.path.exists(self.report_folder):
            os.makedirs(self.report_folder)
            print(f"Created learning report folder: {self.report_folder}")
    
    def get_state(self, user_interaction: Dict) -> str:
        """Convert user interaction to state representation"""
        # Create a state based on current interaction context
        state_parts = []
        
        # Add interaction type
        state_parts.append(f"type_{user_interaction.get('type', 'unknown')}")
        
        # Add time of day (morning, afternoon, evening, night)
        hour = datetime.now().hour
        if 6 <= hour < 12:
            time_period = "morning"
        elif 12 <= hour < 17:
            time_period = "afternoon"
        elif 17 <= hour < 21:
            time_period = "evening"
        else:
            time_period = "night"
        state_parts.append(f"time_{time_period}")
        
        # Add user emotion if available
        if 'emotion' in user_interaction:
            state_parts.append(f"emotion_{user_interaction['emotion']}")
        
        # Add detected object if available
        if 'object' in user_interaction:
            state_parts.append(f"object_{user_interaction['object']}")
        
        # Add voice command if available
        if 'voice_command' in user_interaction:
            state_parts.append(f"voice_{user_interaction['voice_command']}")
        
        return "_".join(state_parts)
    
    def get_action(self, state: str) -> str:
        """Choose action using epsilon-greedy policy"""
        if np.random.random() <= self.epsilon:
            # Exploration: random action
            return random.choice(self.get_possible_actions(state))
        else:
            # Exploitation: best known action
            return self.get_best_action(state)
    
    def get_possible_actions(self, state: str) -> List[str]:
        """Get list of possible actions for a given state"""
        base_actions = [
            'provide_helpful_response',
            'ask_clarifying_question',
            'suggest_alternative',
            'provide_detailed_explanation',
            'use_voice_response',
            'use_text_response',
            'show_visual_aid',
            'adapt_response_style',
            'provide_encouragement',
            'suggest_learning_path'
        ]
        
        # Add context-specific actions
        if 'emotion' in state:
            base_actions.extend(['emotional_support', 'mood_adaptation'])
        if 'object' in state:
            base_actions.extend(['object_description', 'object_education'])
        if 'voice' in state:
            base_actions.extend(['voice_optimization', 'command_suggestion'])
        
        return base_actions
    
    def get_best_action(self, state: str) -> str:
        """Get the best action for a given state based on Q-values"""
        if state not in self.q_table:
            # Initialize Q-values for new state
            self.q_table[state] = {action: 0.0 for action in self.get_possible_actions(state)}
        
        q_values = self.q_table[state]
        return max(q_values, key=q_values.get)
    
    def calculate_reward(self, user_interaction: Dict, action: str, outcome: Dict) -> float:
        """Calculate reward based on interaction outcome"""
        base_reward = 0.0
        
        # Reward for successful interaction
        if outcome.get('success', False):
            base_reward += 10.0
        
        # Reward for user satisfaction
        satisfaction = outcome.get('satisfaction', 0.0)
        base_reward += satisfaction * 5.0
        
        # Reward for learning new patterns
        if outcome.get('new_pattern_learned', False):
            base_reward += 15.0
        
        # Reward for efficient response time
        response_time = outcome.get('response_time', 0.0)
        if response_time < 2.0:  # Fast response
            base_reward += 5.0
        elif response_time > 10.0:  # Slow response
            base_reward -= 5.0
        
        # Reward for adaptive behavior
        if outcome.get('adaptive_behavior', False):
            base_reward += 8.0
        
        # Penalty for errors
        if outcome.get('error', False):
            base_reward -= 10.0
        
        # Penalty for user confusion
        if outcome.get('user_confused', False):
            base_reward -= 8.0
        
        return base_reward
    
    def learn(self, state: str, action: str, reward: float, next_state: str, done: bool):
        """Learn from experience using Q-learning"""
        # Store experience in memory
        self.memory.append((state, action, reward, next_state, done))
        
        # Initialize Q-values if needed
        if state not in self.q_table:
            self.q_table[state] = {action: 0.0 for action in self.get_possible_actions(state)}
        if next_state not in self.q_table:
            self.q_table[next_state] = {action: 0.0 for action in self.get_possible_actions(next_state)}
        
        # Q-learning update
        current_q = self.q_table[state].get(action, 0.0)
        next_max_q = max(self.q_table[next_state].values()) if not done else 0.0
        new_q = current_q + self.learning_rate * (reward + self.gamma * next_max_q - current_q)
        self.q_table[state][action] = new_q
        
        # Decay epsilon
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
    
    def record_interaction(self, interaction_data: Dict):
        """Record a user interaction for learning"""
        # Extract interaction details
        interaction_type = interaction_data.get('type', 'unknown')
        success = interaction_data.get('success', False)
        satisfaction = interaction_data.get('satisfaction', 0.0)
        response_time = interaction_data.get('response_time', 0.0)
        
        # Update learning categories
        if interaction_type in self.learning_categories:
            category = self.learning_categories[interaction_type]
            category['interactions'] += 1
            
            # Update accuracy based on success
            if category['interactions'] > 0:
                current_accuracy = category['accuracy']
                new_accuracy = (current_accuracy * (category['interactions'] - 1) + (1.0 if success else 0.0)) / category['interactions']
                category['accuracy'] = new_accuracy
        
        # Record daily statistics
        today = datetime.now().strftime('%Y-%m-%d')
        
        # Find or create today's record
        today_record = None
        for record in self.learning_history:
            if record['date'] == today:
                today_record = record
                break
        
        if today_record is None:
            today_record = {
                'date': today,
                'interactions': 0,
                'total_reward': 0.0,
                'average_accuracy': 0.0,
                'categories': {cat: {'interactions': 0, 'accuracy': 0.0} for cat in self.learning_categories}
            }
            self.learning_history.append(today_record)
        
        # Update today's record
        today_record['interactions'] += 1
        
        # Calculate reward for this interaction
        reward = self.calculate_reward(interaction_data, 'interaction', {
            'success': success,
            'satisfaction': satisfaction,
            'response_time': response_time
        })
        today_record['total_reward'] += reward
        
        # Update category statistics
        if interaction_type in today_record['categories']:
            cat_record = today_record['categories'][interaction_type]
            cat_record['interactions'] += 1
            if cat_record['interactions'] > 0:
                current_acc = cat_record['accuracy']
                new_acc = (current_acc * (cat_record['interactions'] - 1) + (1.0 if success else 0.0)) / cat_record['interactions']
                cat_record['accuracy'] = new_acc
        
        # Calculate overall accuracy for today
        total_interactions = sum(cat['interactions'] for cat in today_record['categories'].values())
        if total_interactions > 0:
            total_accuracy = sum(cat['accuracy'] * cat['interactions'] for cat in today_record['categories'].values())
            today_record['average_accuracy'] = total_accuracy / total_interactions
        
        # Save learning data
        self.save_learning_data()
    
    def generate_daily_report(self):
        """Generate daily learning report with visualizations"""
        today = datetime.now().strftime('%Y-%m-%d')
        report_filename = f"learning_report_{today}.png"
        report_path = os.path.join(self.report_folder, report_filename)
        
        # Get today's data
        today_data = None
        for record in self.learning_history:
            if record['date'] == today:
                today_data = record
                break
        
        if not today_data:
            print("No learning data available for today.")
            return None
        
        # Create comprehensive visualization
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle(f'Trinetra 2.0 Daily Learning Report - {today}', fontsize=16, fontweight='bold')
        
        # Plot 1: Category Performance
        categories = list(today_data['categories'].keys())
        accuracies = [today_data['categories'][cat]['accuracy'] for cat in categories]
        interactions = [today_data['categories'][cat]['interactions'] for cat in categories]
        
        bars = ax1.bar(categories, accuracies, color='skyblue', alpha=0.7)
        ax1.set_title('Category Accuracy Today', fontweight='bold')
        ax1.set_ylabel('Accuracy')
        ax1.set_ylim(0, 1)
        
        # Add interaction counts on bars
        for bar, interaction in zip(bars, interactions):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                    f'{interaction}', ha='center', va='bottom', fontweight='bold')
        
        # Plot 2: Learning Progress Over Time (last 7 days)
        recent_dates = []
        recent_accuracies = []
        recent_rewards = []
        
        for i in range(7):
            date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            for record in self.learning_history:
                if record['date'] == date:
                    recent_dates.insert(0, date)
                    recent_accuracies.insert(0, record['average_accuracy'])
                    recent_rewards.insert(0, record['total_reward'])
                    break
        
        if recent_dates:
            ax2.plot(recent_dates, recent_accuracies, marker='o', linewidth=2, color='green', label='Accuracy')
            ax2.set_title('Learning Progress (Last 7 Days)', fontweight='bold')
            ax2.set_ylabel('Average Accuracy')
            ax2.tick_params(axis='x', rotation=45)
            ax2.grid(True, alpha=0.3)
            
            # Add reward line on secondary axis
            ax2_twin = ax2.twinx()
            ax2_twin.plot(recent_dates, recent_rewards, marker='s', linewidth=2, color='orange', label='Rewards')
            ax2_twin.set_ylabel('Total Rewards', color='orange')
            ax2_twin.tick_params(axis='y', labelcolor='orange')
        
        # Plot 3: Interaction Distribution
        interaction_data = [(cat, today_data['categories'][cat]['interactions']) for cat in categories]
        interaction_data.sort(key=lambda x: x[1], reverse=True)
        
        if any(interactions):
            labels, values = zip(*interaction_data)
            colors = plt.cm.Set3(np.linspace(0, 1, len(labels)))
            ax3.pie(values, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90)
            ax3.set_title('Interaction Distribution Today', fontweight='bold')
        
        # Plot 4: Learning Efficiency
        efficiency_metrics = {
            'Total Interactions': today_data['interactions'],
            'Average Accuracy': f"{today_data['average_accuracy']:.2%}",
            'Total Rewards': f"{today_data['total_reward']:.1f}",
            'Learning Rate': f"{self.epsilon:.3f}"
        }
        
        y_pos = np.arange(len(efficiency_metrics))
        values = [today_data['interactions'], 
                 today_data['average_accuracy'] * 100, 
                 today_data['total_reward'], 
                 self.epsilon * 100]
        
        bars = ax4.barh(y_pos, values, color=['blue', 'green', 'orange', 'red'], alpha=0.7)
        ax4.set_yticks(y_pos)
        ax4.set_yticklabels(efficiency_metrics.keys())
        ax4.set_title('Learning Efficiency Metrics', fontweight='bold')
        ax4.set_xlabel('Value')
        
        # Add value labels on bars
        for bar, value in zip(bars, values):
            width = bar.get_width()
            ax4.text(width + max(values) * 0.01, bar.get_y() + bar.get_height()/2,
                    f'{value:.1f}', ha='left', va='center', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(report_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Daily learning report saved: {report_path}")
        return report_path
    
    def get_learning_summary(self) -> Dict:
        """Get a summary of current learning status"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        # Find today's data
        today_data = None
        for record in self.learning_history:
            if record['date'] == today:
                today_data = record
                break
        
        summary = {
            'date': today,
            'total_interactions': today_data['interactions'] if today_data else 0,
            'average_accuracy': today_data['average_accuracy'] if today_data else 0.0,
            'total_reward': today_data['total_reward'] if today_data else 0.0,
            'learning_rate': self.epsilon,
            'categories': {}
        }
        
        # Add category summaries
        for category, data in self.learning_categories.items():
            summary['categories'][category] = {
                'interactions': data['interactions'],
                'accuracy': data['accuracy'],
                'weight': data['weight']
            }
        
        return summary
    
    def save_learning_data(self):
        """Save learning data to file"""
        data = {
            'q_table': self.q_table,
            'learning_history': self.learning_history,
            'learning_categories': self.learning_categories,
            'epsilon': self.epsilon
        }
        
        data_path = os.path.join(self.report_folder, 'learning_data.pkl')
        with open(data_path, 'wb') as f:
            pickle.dump(data, f)
    
    def load_learning_data(self):
        """Load learning data from file"""
        # Initialize default learning categories
        default_categories = {
            'emotion_detection': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'object_recognition': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'voice_commands': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'performance_analysis': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'recommendations': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'ai_chat': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0},
            'math_solving': {'weight': 1.0, 'accuracy': 0.0, 'interactions': 0}
        }
        
        data_path = os.path.join(self.report_folder, 'learning_data.pkl')
        if os.path.exists(data_path):
            try:
                with open(data_path, 'rb') as f:
                    data = pickle.load(f)
                
                self.q_table = data.get('q_table', {})
                self.learning_history = data.get('learning_history', [])
                self.learning_categories = data.get('learning_categories', default_categories)
                self.epsilon = data.get('epsilon', 1.0)
                
                print("Learning data loaded successfully.")
            except Exception as e:
                print(f"Error loading learning data: {e}")
                # Ensure default values are set even if loading fails
                self.learning_categories = default_categories
        else:
            # If no saved data exists, use defaults
            self.learning_categories = default_categories
    
    def adapt_response(self, user_interaction: Dict) -> Dict:
        """Adapt response based on learned patterns"""
        state = self.get_state(user_interaction)
        action = self.get_action(state)
        
        # Record interaction for learning
        self.record_interaction(user_interaction)
        
        # Generate adaptive response
        response = {
            'action': action,
            'confidence': self.q_table.get(state, {}).get(action, 0.0),
            'learning_rate': self.epsilon,
            'suggestions': self.get_adaptive_suggestions(user_interaction)
        }
        
        return response
    
    def get_adaptive_suggestions(self, user_interaction: Dict) -> List[str]:
        """Get adaptive suggestions based on learning history"""
        suggestions = []
        interaction_type = user_interaction.get('type', 'unknown')
        
        # Get category performance
        if interaction_type in self.learning_categories:
            category = self.learning_categories[interaction_type]
            
            if category['accuracy'] < 0.7:
                suggestions.append(f"Consider improving {interaction_type} accuracy")
            
            if category['interactions'] < 5:
                suggestions.append(f"More practice needed in {interaction_type}")
        
        # General learning suggestions
        if self.epsilon > 0.5:
            suggestions.append("Continue exploring new interaction patterns")
        else:
            suggestions.append("Focus on optimizing known successful patterns")
        
        return suggestions

# Global DRL agent instance
drl_agent = DRLAgent()

def record_user_interaction(interaction_data: Dict):
    """Record a user interaction for learning"""
    drl_agent.record_interaction(interaction_data)

def get_adaptive_response(user_interaction: Dict) -> Dict:
    """Get adaptive response based on learning"""
    return drl_agent.adapt_response(user_interaction)

def generate_daily_learning_report():
    """Generate and save daily learning report"""
    return drl_agent.generate_daily_report()

def get_learning_summary() -> Dict:
    """Get current learning summary"""
    return drl_agent.get_learning_summary()

def main():
    """Test the DRL learning system"""
    print("=== Trinetra 2.0 DRL Learning System ===")
    
    # Test interactions
    test_interactions = [
        {
            'type': 'emotion_detection',
            'success': True,
            'satisfaction': 0.8,
            'response_time': 1.5,
            'emotion': 'happy'
        },
        {
            'type': 'object_recognition',
            'success': True,
            'satisfaction': 0.9,
            'response_time': 2.0,
            'object': 'phone'
        },
        {
            'type': 'voice_commands',
            'success': False,
            'satisfaction': 0.3,
            'response_time': 5.0,
            'voice_command': 'unknown_command'
        }
    ]
    
    # Record test interactions
    for interaction in test_interactions:
        record_user_interaction(interaction)
        print(f"Recorded interaction: {interaction['type']}")
    
    # Generate report
    report_path = generate_daily_learning_report()
    if report_path:
        print(f"Learning report generated: {report_path}")
    
    # Show summary
    summary = get_learning_summary()
    print("\nLearning Summary:")
    print(f"Total interactions today: {summary['total_interactions']}")
    print(f"Average accuracy: {summary['average_accuracy']:.2%}")
    print(f"Learning rate: {summary['learning_rate']:.3f}")

if __name__ == "__main__":
    main() 