# -*- coding: utf-8 -*-
"""
Training Scheduler for Trinetra 2.0
Features:
- Automated 3-hour daily training sessions
- Integration with existing DRL learning system
- Progressive difficulty scheduling
- Real-time model improvement tracking
- Maximum reward optimization
"""

import os
import json
import time
import threading
import schedule
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import pickle
import random
import matplotlib.pyplot as plt
import shutil

# Import existing modules
try:
    from learning_drl import drl_agent, record_user_interaction, get_learning_summary
    from dataset_generator import ProgressiveDatasetGenerator
except ImportError as e:
    print(f"Error importing modules: {e}")

class TrainingScheduler:
    def __init__(self):
        """Initialize the training scheduler"""
        self.is_running = False
        self.current_session = None
        self.session_thread = None
        self.dataset_generator = ProgressiveDatasetGenerator()
        
        # Training configuration
        self.session_duration = 5 * 3600  # 5 hours in seconds
        self.daily_schedule_time = "09:00"  # Start at 9 AM daily
        self.auto_start = True
        
        # Session tracking
        self.session_history = []
        self.performance_metrics = []
        
        # Integration with existing learning system
        self.learning_integration = True
        
        # Add missing attributes
        self.difficulty_level = 1.0
        self.max_difficulty = 10.0
        self.current_day = 1
        self.current_session = 1
        
    def start_scheduled_training(self):
        """Start the scheduled training system"""
        print("🤖 Trinetra 2.0 Training Scheduler")
        print("=" * 50)
        print(f"⏰ Daily training scheduled at: {self.daily_schedule_time}")
        print(f"⏱️  Session duration: {self.session_duration/3600:.1f} hours")
        print(f"🔄 Auto-start: {'Enabled' if self.auto_start else 'Disabled'}")
        print("=" * 50)
        
        # Schedule daily training
        schedule.every().day.at(self.daily_schedule_time).do(self.run_daily_training)
        
        # Start immediately if auto-start is enabled
        if self.auto_start:
            print("🚀 Starting immediate training session...")
            self.run_daily_training()
        
        # Keep the scheduler running
        self.is_running = True
        while self.is_running:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    def run_daily_training(self):
        """Run a complete daily training session"""
        print(f"\n🎯 Starting Daily Training Session")
        print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Start session in a separate thread
        self.session_thread = threading.Thread(target=self.execute_training_session, daemon=True)
        self.session_thread.start()
    
    def execute_training_session(self):
        """Execute the actual training session"""
        session_start = time.time()
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        print(f"🚀 Training Session {session_id} Started")
        print(f"⏰ Duration: {self.session_duration/3600:.1f} hours")
        
        # Generate dataset for this session
        daily_dataset = self.dataset_generator.generate_daily_dataset()
        
        # Initialize session tracking
        session_data = {
            'session_id': session_id,
            'start_time': datetime.now().isoformat(),
            'dataset': daily_dataset,
            'interactions': [],
            'rewards': [],
            'performance_metrics': {}
        }
        
        # Execute training with dataset
        self.train_with_dataset(daily_dataset, session_data)
        
        # End session
        session_end = time.time()
        session_duration = session_end - session_start
        
        session_data['end_time'] = datetime.now().isoformat()
        session_data['duration'] = session_duration
        session_data['total_rewards'] = sum(session_data['rewards'])
        session_data['avg_reward'] = sum(session_data['rewards']) / len(session_data['rewards']) if session_data['rewards'] else 0
        
        # Save session data
        self.save_session_data(session_data)
        
        # Update learning system
        if self.learning_integration:
            self.update_learning_system(session_data)
        
        # Generate session report
        self.generate_session_report(session_data)
        
        print(f"\n✅ Training Session {session_id} Completed")
        print(f"⏱️  Duration: {session_duration/3600:.2f} hours")
        print(f"🏆 Total Rewards: {session_data['total_rewards']:.1f}")
        print(f"📊 Average Reward: {session_data['avg_reward']:.2f}")
    
    def train_with_dataset(self, dataset: Dict, session_data: Dict):
        """Train the model using the generated dataset, continuing until session time is up."""
        print(f"\n📚 Training with {dataset['total_samples']} samples")
        print("=" * 40)
        
        session_end_time = time.time() + self.session_duration
        samples_processed = 0
        session_start_time = time.time()
        last_complexity_update = session_start_time
        complexity_update_interval = 10 * 60  # 10 minutes in seconds
        
        try:
            while time.time() < session_end_time:
                current_time = time.time()
                
                # Check if it's time to update complexity (every 10 minutes)
                if current_time - last_complexity_update >= complexity_update_interval:
                    self.difficulty_level = min(self.difficulty_level + 0.5, self.max_difficulty)
                    last_complexity_update = current_time
                    print(f"\n📈 Complexity increased to {self.difficulty_level:.1f} after 10 minutes")
                    
                    # Sync dataset generator's difficulty level
                    self.dataset_generator.difficulty_level = self.difficulty_level
                    
                    # Generate new dataset with updated complexity
                    try:
                        print("🔄 Generating new dataset with updated complexity...")
                        dataset = self.dataset_generator.generate_daily_dataset()
                        print(f"📊 New dataset generated with {dataset['total_samples']} samples")
                    except Exception as e:
                        print(f"⚠️ Warning: Could not generate new dataset: {e}")
                        print("Continuing with current dataset...")
                
                # Process each category in the current dataset
                for category, category_data in dataset['categories'].items():
                    print(f"\n🎯 Training Category: {category}")
                    print(f"📊 Samples: {len(category_data['samples'])}")
                    print(f"🎯 Complexity: {category_data['complexity']:.1f}")
                    
                    for sample in category_data['samples']:
                        # Check if session time is up
                        if time.time() >= session_end_time:
                            print(f"\n⏰ Session time limit reached. Processed {samples_processed} samples.")
                            return
                        
                        try:
                            # Process sample
                            reward = self.process_training_sample(sample, category)
                            
                            # Record interaction
                            interaction_data = {
                                'type': category,
                                'success': reward > 0,
                                'satisfaction': min(reward / 20.0, 1.0),  # Normalize reward to satisfaction
                                'response_time': random.uniform(0.5, 2.0),
                                'complexity': sample['complexity'],
                                'expected_reward': sample['expected_reward'],
                                'actual_reward': reward,
                                'timestamp': datetime.now().isoformat()
                            }
                            
                            # Record in learning system
                            if self.learning_integration:
                                try:
                                    record_user_interaction(interaction_data)
                                except Exception as e:
                                    print(f"⚠️ Warning: Could not record interaction: {e}")
                            
                            # Store in session data
                            session_data['interactions'].append(interaction_data)
                            session_data['rewards'].append(reward)
                            
                            samples_processed += 1
                            
                            # Progress update every 10 samples
                            if samples_processed % 10 == 0:
                                elapsed = time.time() - session_start_time
                                remaining = self.session_duration - elapsed
                                progress = (elapsed / self.session_duration) * 100
                                print(f"\r⏳ Progress: {progress:.1f}% | Samples: {samples_processed} | Remaining: {remaining/60:.1f} min | Complexity: {self.difficulty_level:.1f}", end="")
                        except Exception as e:
                            print(f"⚠️ Warning: Error processing sample: {e}")
                            continue
                
                # After processing all current samples, generate more data if time remains
                if time.time() < session_end_time:
                    try:
                        print("\n🔄 Generating additional training data to fill session time...")
                        self.dataset_generator.generate_additional_data(dataset)
                    except Exception as e:
                        print(f"⚠️ Warning: Could not generate additional data: {e}")
            
            print(f"\n✅ Training completed. Processed {samples_processed} samples.")
            print(f"📈 Final complexity level: {self.difficulty_level:.1f}")
        except Exception as e:
            print(f"❌ Error in training loop: {e}")
            print(f"Training stopped. Processed {samples_processed} samples before error.")
    
    def process_training_sample(self, sample: Dict, category: str) -> float:
        """Process a single training sample and return reward"""
        # Simulate processing time
        time.sleep(random.uniform(0.1, 0.5))
        
        # Calculate reward based on complexity and performance
        complexity = sample['complexity']
        expected_reward = sample['expected_reward']
        
        # Simulate performance variation
        performance_factor = random.uniform(0.7, 1.3)  # ±30% variation
        
        # Calculate actual reward
        actual_reward = expected_reward * performance_factor
        
        # Apply complexity bonuses
        if complexity > 5:
            actual_reward *= 1.2  # 20% bonus for high complexity
        elif complexity > 3:
            actual_reward *= 1.1  # 10% bonus for medium complexity
        
        # Add some randomness for realistic training
        actual_reward += random.uniform(-2, 2)
        
        return max(0, actual_reward)  # Ensure non-negative reward
    
    def update_learning_system(self, session_data: Dict):
        """Update the existing learning system with session results"""
        print(f"\n🔄 Updating Learning System...")
        
        try:
            # Update DRL agent with session data
            total_reward = session_data['total_rewards']
            avg_reward = session_data['avg_reward']
            
            # Update learning parameters based on performance
            if avg_reward > 15:
                # High performance - increase difficulty
                if hasattr(drl_agent, 'epsilon') and hasattr(drl_agent, 'epsilon_min'):
                    drl_agent.epsilon = max(drl_agent.epsilon * 0.95, drl_agent.epsilon_min)
                print("📈 High performance detected - increasing difficulty")
            elif avg_reward < 8:
                # Low performance - decrease difficulty
                if hasattr(drl_agent, 'epsilon'):
                    drl_agent.epsilon = min(drl_agent.epsilon * 1.05, 1.0)
                print("📉 Low performance detected - decreasing difficulty")
            
            # Save updated learning data
            if hasattr(drl_agent, 'save_learning_data'):
                drl_agent.save_learning_data()
            
            print("✅ Learning system updated successfully")
        except Exception as e:
            print(f"⚠️ Warning: Could not update learning system: {e}")
            print("Training will continue without learning system updates")
    
    def save_session_data(self, session_data: Dict):
        """Save session data to file"""
        filename = f"training_session_{session_data['session_id']}.json"
        filepath = os.path.join(self.dataset_generator.dataset_folder, filename)
        
        with open(filepath, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        print(f"💾 Session data saved: {filename}")
    
    def generate_session_report(self, session_data: Dict):
        """Generate detailed session report"""
        report = {
            'session_summary': {
                'session_id': session_data['session_id'],
                'start_time': session_data['start_time'],
                'end_time': session_data['end_time'],
                'duration_hours': session_data['duration'] / 3600,
                'total_samples': len(session_data['interactions']),
                'total_rewards': session_data['total_rewards'],
                'average_reward': session_data['avg_reward']
            },
            'category_performance': {},
            'learning_improvements': {},
            'recommendations': []
        }
        
        # Analyze category performance
        category_stats = {}
        for interaction in session_data['interactions']:
            category = interaction['type']
            if category not in category_stats:
                category_stats[category] = {
                    'count': 0,
                    'total_reward': 0,
                    'success_rate': 0,
                    'avg_complexity': 0
                }
            
            stats = category_stats[category]
            stats['count'] += 1
            stats['total_reward'] += interaction['actual_reward']
            stats['success_rate'] += (1 if interaction['success'] else 0)
            stats['avg_complexity'] += interaction['complexity']
        
        # Calculate averages
        for category, stats in category_stats.items():
            stats['avg_reward'] = stats['total_reward'] / stats['count']
            stats['success_rate'] = stats['success_rate'] / stats['count']
            stats['avg_complexity'] = stats['avg_complexity'] / stats['count']
            report['category_performance'][category] = stats
        
        # Generate recommendations
        if session_data['avg_reward'] > 15:
            report['recommendations'].append("Excellent performance! Consider increasing difficulty faster")
        elif session_data['avg_reward'] > 10:
            report['recommendations'].append("Good performance! Maintain current difficulty progression")
        else:
            report['recommendations'].append("Performance needs improvement. Consider reducing difficulty")
        
        # Save report
        report_filename = f"session_report_{session_data['session_id']}.json"
        report_filepath = os.path.join(self.dataset_generator.dataset_folder, report_filename)
        
        with open(report_filepath, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📋 Session report saved: {report_filename}")
    
    def get_training_stats(self) -> Dict:
        """Get overall training statistics"""
        stats = self.dataset_generator.get_training_stats()
        
        # Add scheduler-specific stats
        stats.update({
            'sessions_completed': len(self.session_history),
            'total_training_hours': len(self.session_history) * (self.session_duration / 3600),
            'average_session_reward': sum(self.performance_metrics) / len(self.performance_metrics) if self.performance_metrics else 0,
            'next_session_time': self.daily_schedule_time
        })
        
        return stats
    
    def stop_scheduler(self):
        """Stop the training scheduler"""
        self.is_running = False
        print("🛑 Training scheduler stopped")

    def end_session(self, daily_dataset: Dict):
        """End the training session and prepare for next day"""
        print(f"\n🎯 Session Summary:")
        print(f"📊 Total Samples Generated: {daily_dataset['total_samples']}")
        print(f"🏆 Total Expected Reward: {daily_dataset['total_expected_reward']:.1f}")
        print(f"📈 Average Complexity: {self.difficulty_level:.1f}")
        
        # Save final dataset
        self.save_daily_dataset(daily_dataset)
        
        # Update progress
        self.current_session += 1
        if self.current_session > 1:  # Move to next day after first session
            self.current_day += 1
            self.current_session = 1
            self.difficulty_level = min(self.difficulty_level + 0.5, self.max_difficulty)
        
        self.save_progress()
        
        print(f"\n📅 Next Session: Day {self.current_day}, Session {self.current_session}")
        print(f"🎯 Next Difficulty Level: {self.difficulty_level}")
        
        # Generate session report
        self.generate_session_report(daily_dataset)

        # --- SAVE REPORT AND GRAPH IN AI_Report/Daily_Training_Reports/YYYY-MM-DD/ ---
        print(f"\n📊 Saving daily training reports...")
        today_str = datetime.now().strftime('%Y-%m-%d')
        report_folder = os.path.join('AI_Report', 'Daily_Training_Reports', today_str)
        
        try:
            os.makedirs(report_folder, exist_ok=True)
            print(f"✅ Created/verified folder: {report_folder}")
        except Exception as e:
            print(f"❌ ERROR: Could not create folder {report_folder}: {e}")
            return
        
        # Save text report
        text_report_path = os.path.join(report_folder, f'training_report_{today_str}.txt')
        try:
            with open(text_report_path, 'w', encoding='utf-8') as f:
                f.write(f"=== TRINETRA 2.0 DAILY TRAINING REPORT ===\n")
                f.write(f"Date: {today_str}\n")
                f.write(f"Day: {self.current_day-1 if self.current_session==1 else self.current_day}\n")
                f.write(f"Session Duration: 5.0 hours\n")
                f.write(f"Total Samples: {daily_dataset['total_samples']}\n")
                f.write(f"Total Expected Reward: {daily_dataset['total_expected_reward']:.1f}\n")
                f.write(f"Final Complexity Level: {self.difficulty_level:.1f}\n")
                f.write(f"Categories Trained: {', '.join(daily_dataset['categories'].keys())}\n\n")
                
                # Add category details
                f.write("=== CATEGORY PERFORMANCE ===\n")
                for category, data in daily_dataset['categories'].items():
                    f.write(f"{category}:\n")
                    f.write(f"  Samples: {len(data['samples'])}\n")
                    f.write(f"  Complexity: {data['complexity']:.1f}\n")
                    f.write(f"  Expected Reward: {data['expected_total_reward']:.1f}\n\n")
            print(f"✅ Saved text report: {text_report_path}")
        except Exception as e:
            print(f"❌ ERROR: Could not save text report: {e}")
        
        # Save performance graph
        try:
            print("📈 Generating performance graph...")
            rewards = [cat['expected_total_reward'] for cat in daily_dataset['categories'].values()]
            cats = list(daily_dataset['categories'].keys())
            
            plt.figure(figsize=(12, 8))
            
            # Create subplot for rewards
            plt.subplot(2, 1, 1)
            bars = plt.bar(cats, rewards, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8'])
            plt.title(f'Training Rewards by Category - {today_str}', fontsize=16, fontweight='bold')
            plt.ylabel('Expected Reward', fontsize=12)
            plt.xticks(rotation=45, ha='right')
            
            # Add value labels on bars
            for bar, reward in zip(bars, rewards):
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(rewards)*0.01, 
                        f'{reward:.0f}', ha='center', va='bottom', fontweight='bold')
            
            # Create subplot for complexity progression
            plt.subplot(2, 1, 2)
            complexities = [cat['complexity'] for cat in daily_dataset['categories'].values()]
            plt.bar(cats, complexities, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8'])
            plt.title(f'Final Complexity by Category - {today_str}', fontsize=16, fontweight='bold')
            plt.ylabel('Complexity Level', fontsize=12)
            plt.xticks(rotation=45, ha='right')
            
            # Add value labels on bars
            for i, complexity in enumerate(complexities):
                plt.text(i, complexity + max(complexities)*0.01, f'{complexity:.1f}', 
                        ha='center', va='bottom', fontweight='bold')
            
            plt.tight_layout()
            graph_path = os.path.join(report_folder, f'performance_graph_{today_str}.png')
            plt.savefig(graph_path, dpi=300, bbox_inches='tight')
            plt.close()
            print(f"✅ Saved performance graph: {graph_path}")
            
        except Exception as e:
            print(f"❌ ERROR: Could not save performance graph: {e}")
            import traceback
            traceback.print_exc()
        
        print(f"\n🎉 Daily training reports saved successfully!")
        print(f"📁 Location: {report_folder}")
        print(f"📄 Text Report: training_report_{today_str}.txt")
        print(f"📊 Performance Graph: performance_graph_{today_str}.png")
        
        # Generate session report (JSON)
        self.generate_session_report(daily_dataset)

# Global training scheduler instance
training_scheduler = TrainingScheduler()

def start_automated_training():
    """Start automated daily training"""
    training_scheduler.start_scheduled_training()

def get_training_progress():
    """Get current training progress"""
    return training_scheduler.get_training_stats()

def main():
    """Main function to run the training scheduler"""
    print("🤖 Trinetra 2.0 Automated Training System")
    print("=" * 60)
    
    try:
        start_automated_training()
    except KeyboardInterrupt:
        print("\n\n🛑 Training interrupted by user")
        training_scheduler.stop_scheduler()
    except Exception as e:
        print(f"\n❌ Error in training system: {e}")
        training_scheduler.stop_scheduler()

if __name__ == "__main__":
    main() 