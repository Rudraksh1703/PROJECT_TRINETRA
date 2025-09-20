# -*- coding: utf-8 -*-
"""
Training Dashboard for Trinetra 2.0
Features:
- Real-time training progress monitoring
- Performance visualization
- Model improvement tracking
- Training session management
- Reward optimization analysis
"""

import os
import json
import time
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# Import training modules
try:
    from training_scheduler import training_scheduler, get_training_progress
    from learning_drl import get_learning_summary
except ImportError as e:
    print(f"Error importing modules: {e}")

class TrainingDashboard:
    def __init__(self):
        """Initialize the training dashboard"""
        self.is_running = False
        self.update_interval = 30  # Update every 30 seconds
        self.dashboard_data = {
            'training_stats': {},
            'learning_summary': {},
            'session_history': [],
            'performance_trends': [],
            'category_performance': {}
        }
        
        # Dashboard configuration
        self.auto_refresh = True
        self.show_realtime = True
        
    def start_dashboard(self):
        """Start the training dashboard"""
        print("📊 Trinetra 2.0 Training Dashboard")
        print("=" * 60)
        print("🔄 Auto-refresh: Enabled")
        print("📈 Real-time monitoring: Active")
        print("=" * 60)
        
        self.is_running = True
        
        # Start data collection thread
        data_thread = threading.Thread(target=self.collect_data, daemon=True)
        data_thread.start()
        
        # Start dashboard display
        self.display_dashboard()
    
    def collect_data(self):
        """Collect training data in background"""
        while self.is_running:
            try:
                # Get training statistics
                self.dashboard_data['training_stats'] = get_training_progress()
                
                # Get learning summary
                self.dashboard_data['learning_summary'] = get_learning_summary()
                
                # Load session history
                self.load_session_history()
                
                # Update performance trends
                self.update_performance_trends()
                
                time.sleep(self.update_interval)
                
            except Exception as e:
                print(f"Error collecting data: {e}")
                time.sleep(self.update_interval)
    
    def load_session_history(self):
        """Load training session history"""
        dataset_folder = "Trinetra_Progressive_Datasets"
        if not os.path.exists(dataset_folder):
            return
        
        session_files = [f for f in os.listdir(dataset_folder) if f.startswith('training_session_')]
        session_files.sort()
        
        self.dashboard_data['session_history'] = []
        for session_file in session_files[-10:]:  # Last 10 sessions
            try:
                with open(os.path.join(dataset_folder, session_file), 'r') as f:
                    session_data = json.load(f)
                self.dashboard_data['session_history'].append(session_data)
            except Exception as e:
                print(f"Error loading session {session_file}: {e}")
    
    def update_performance_trends(self):
        """Update performance trends data"""
        if not self.dashboard_data['session_history']:
            return
        
        trends = []
        for session in self.dashboard_data['session_history']:
            trend_data = {
                'date': session.get('start_time', ''),
                'total_rewards': session.get('total_rewards', 0),
                'avg_reward': session.get('avg_reward', 0),
                'samples_processed': len(session.get('interactions', [])),
                'duration_hours': session.get('duration', 0) / 3600
            }
            trends.append(trend_data)
        
        self.dashboard_data['performance_trends'] = trends
    
    def display_dashboard(self):
        """Display the main dashboard"""
        while self.is_running:
            try:
                # Clear screen (platform independent)
                os.system('cls' if os.name == 'nt' else 'clear')
                
                # Display dashboard header
                self.display_header()
                
                # Display training statistics
                self.display_training_stats()
                
                # Display learning progress
                self.display_learning_progress()
                
                # Display recent sessions
                self.display_recent_sessions()
                
                # Display performance trends
                self.display_performance_trends()
                
                # Display category performance
                self.display_category_performance()
                
                # Display recommendations
                self.display_recommendations()
                
                # Wait for next update
                if self.auto_refresh:
                    print(f"\n🔄 Auto-refresh in {self.update_interval} seconds... (Press Ctrl+C to stop)")
                    time.sleep(self.update_interval)
                else:
                    input("\nPress Enter to refresh...")
                    
            except KeyboardInterrupt:
                print("\n\n🛑 Dashboard stopped by user")
                self.is_running = False
                break
            except Exception as e:
                print(f"\n❌ Error in dashboard: {e}")
                time.sleep(5)
    
    def display_header(self):
        """Display dashboard header"""
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"📊 Trinetra 2.0 Training Dashboard | {current_time}")
        print("=" * 80)
    
    def display_training_stats(self):
        """Display training statistics"""
        stats = self.dashboard_data['training_stats']
        
        print("🎯 TRAINING STATISTICS")
        print("-" * 40)
        print(f"📅 Current Day: {stats.get('current_day', 0)}")
        print(f"🔄 Current Session: {stats.get('current_session', 0)}")
        print(f"📈 Difficulty Level: {stats.get('difficulty_level', 0):.1f}")
        print(f"📊 Progress: {stats.get('progress_percentage', 0):.1f}%")
        print(f"⏰ Next Session: {stats.get('next_session_time', 'N/A')}")
        print()
    
    def display_learning_progress(self):
        """Display learning progress"""
        learning = self.dashboard_data['learning_summary']
        
        print("🧠 LEARNING PROGRESS")
        print("-" * 40)
        print(f"📅 Date: {learning.get('date', 'N/A')}")
        print(f"🔄 Total Interactions: {learning.get('total_interactions', 0)}")
        print(f"📊 Average Accuracy: {learning.get('average_accuracy', 0):.2%}")
        print(f"🏆 Total Rewards: {learning.get('total_reward', 0):.1f}")
        print(f"📈 Learning Rate: {learning.get('learning_rate', 0):.3f}")
        print()
    
    def display_recent_sessions(self):
        """Display recent training sessions"""
        sessions = self.dashboard_data['session_history']
        
        print("📋 RECENT TRAINING SESSIONS")
        print("-" * 40)
        
        if not sessions:
            print("No training sessions found.")
            print()
            return
        
        for i, session in enumerate(sessions[-5:], 1):  # Show last 5 sessions
            session_id = session.get('session_id', 'Unknown')
            start_time = session.get('start_time', '')
            total_rewards = session.get('total_rewards', 0)
            avg_reward = session.get('avg_reward', 0)
            samples = len(session.get('interactions', []))
            
            # Parse start time
            try:
                start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                start_str = start_dt.strftime('%m-%d %H:%M')
            except:
                start_str = start_time[:16]
            
            print(f"{i}. {session_id} | {start_str} | Rewards: {total_rewards:.1f} | Avg: {avg_reward:.1f} | Samples: {samples}")
        
        print()
    
    def display_performance_trends(self):
        """Display performance trends"""
        trends = self.dashboard_data['performance_trends']
        
        print("📈 PERFORMANCE TRENDS")
        print("-" * 40)
        
        if len(trends) < 2:
            print("Insufficient data for trends analysis.")
            print()
            return
        
        # Calculate trends
        recent_trends = trends[-5:]  # Last 5 sessions
        avg_rewards = [t['avg_reward'] for t in recent_trends]
        total_rewards = [t['total_rewards'] for t in recent_trends]
        
        if len(avg_rewards) >= 2:
            reward_trend = "📈 Increasing" if avg_rewards[-1] > avg_rewards[0] else "📉 Decreasing"
            avg_improvement = (avg_rewards[-1] - avg_rewards[0]) / len(avg_rewards)
            
            print(f"🎯 Reward Trend: {reward_trend}")
            print(f"📊 Average Improvement per Session: {avg_improvement:+.2f}")
            print(f"🏆 Best Session: {max(total_rewards):.1f} rewards")
            print(f"📉 Worst Session: {min(total_rewards):.1f} rewards")
        else:
            print("Collecting trend data...")
        
        print()
    
    def display_category_performance(self):
        """Display category performance"""
        learning = self.dashboard_data['learning_summary']
        categories = learning.get('categories', {})
        
        print("🎯 CATEGORY PERFORMANCE")
        print("-" * 40)
        
        if not categories:
            print("No category data available.")
            print()
            return
        
        # Sort categories by accuracy
        sorted_categories = sorted(
            categories.items(),
            key=lambda x: x[1]['accuracy'],
            reverse=True
        )
        
        for category, data in sorted_categories[:5]:  # Top 5 categories
            if data['interactions'] > 0:
                category_name = category.replace('_', ' ').title()
                accuracy = data['accuracy']
                interactions = data['interactions']
                weight = data['weight']
                
                # Performance indicator
                if accuracy > 0.8:
                    indicator = "🟢"
                elif accuracy > 0.6:
                    indicator = "🟡"
                else:
                    indicator = "🔴"
                
                print(f"{indicator} {category_name}: {accuracy:.1%} ({interactions} interactions)")
        
        print()
    
    def display_recommendations(self):
        """Display training recommendations"""
        print("💡 TRAINING RECOMMENDATIONS")
        print("-" * 40)
        
        stats = self.dashboard_data['training_stats']
        learning = self.dashboard_data['learning_summary']
        
        recommendations = []
        
        # Difficulty recommendations
        difficulty = stats.get('difficulty_level', 0)
        if difficulty < 3:
            recommendations.append("🎯 Consider increasing difficulty faster for better learning")
        elif difficulty > 7:
            recommendations.append("📉 High difficulty detected - monitor performance closely")
        
        # Performance recommendations
        avg_accuracy = learning.get('average_accuracy', 0)
        if avg_accuracy < 0.6:
            recommendations.append("📚 Focus on improving accuracy before increasing complexity")
        elif avg_accuracy > 0.8:
            recommendations.append("🚀 Excellent performance! Ready for more challenging tasks")
        
        # Session recommendations
        total_interactions = learning.get('total_interactions', 0)
        if total_interactions < 10:
            recommendations.append("🔄 More training sessions needed for optimal learning")
        elif total_interactions > 50:
            recommendations.append("📊 Good training volume - focus on quality over quantity")
        
        if recommendations:
            for i, rec in enumerate(recommendations, 1):
                print(f"{i}. {rec}")
        else:
            print("✅ Training is progressing well - continue current approach")
        
        print()
    
    def generate_performance_report(self):
        """Generate comprehensive performance report"""
        print("📊 Generating Performance Report...")
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'training_stats': self.dashboard_data['training_stats'],
            'learning_summary': self.dashboard_data['learning_summary'],
            'session_analysis': self.analyze_sessions(),
            'performance_metrics': self.calculate_performance_metrics(),
            'recommendations': self.generate_ai_recommendations()
        }
        
        # Save report
        report_filename = f"dashboard_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_filepath = os.path.join("Trinetra_Progressive_Datasets", report_filename)
        
        with open(report_filepath, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📋 Performance report saved: {report_filename}")
        return report
    
    def analyze_sessions(self) -> Dict:
        """Analyze training sessions"""
        sessions = self.dashboard_data['session_history']
        
        if not sessions:
            return {}
        
        analysis = {
            'total_sessions': len(sessions),
            'total_training_hours': sum(s.get('duration', 0) for s in sessions) / 3600,
            'total_samples_processed': sum(len(s.get('interactions', [])) for s in sessions),
            'average_session_reward': sum(s.get('avg_reward', 0) for s in sessions) / len(sessions),
            'best_session': max(sessions, key=lambda x: x.get('total_rewards', 0)),
            'worst_session': min(sessions, key=lambda x: x.get('total_rewards', 0))
        }
        
        return analysis
    
    def calculate_performance_metrics(self) -> Dict:
        """Calculate performance metrics"""
        trends = self.dashboard_data['performance_trends']
        
        if len(trends) < 2:
            return {}
        
        rewards = [t['avg_reward'] for t in trends]
        
        metrics = {
            'trend_direction': 'increasing' if rewards[-1] > rewards[0] else 'decreasing',
            'improvement_rate': (rewards[-1] - rewards[0]) / len(rewards),
            'consistency_score': 1 - (np.std(rewards) / np.mean(rewards)) if np.mean(rewards) > 0 else 0,
            'peak_performance': max(rewards),
            'average_performance': np.mean(rewards)
        }
        
        return metrics
    
    def generate_ai_recommendations(self) -> List[str]:
        """Generate AI-powered recommendations"""
        recommendations = []
        
        stats = self.dashboard_data['training_stats']
        learning = self.dashboard_data['learning_summary']
        metrics = self.calculate_performance_metrics()
        
        # Difficulty optimization
        difficulty = stats.get('difficulty_level', 0)
        if difficulty < 4 and learning.get('average_accuracy', 0) > 0.7:
            recommendations.append("Increase difficulty progression rate by 25%")
        elif difficulty > 6 and learning.get('average_accuracy', 0) < 0.5:
            recommendations.append("Reduce difficulty level by 0.5 for better learning")
        
        # Training optimization
        if metrics.get('consistency_score', 0) < 0.7:
            recommendations.append("Focus on consistency improvement before complexity increase")
        
        # Session optimization
        if stats.get('sessions_completed', 0) < 5:
            recommendations.append("Increase training frequency to accelerate learning")
        
        return recommendations
    
    def stop_dashboard(self):
        """Stop the dashboard"""
        self.is_running = False
        print("🛑 Dashboard stopped")

# Global dashboard instance
training_dashboard = TrainingDashboard()

def start_dashboard():
    """Start the training dashboard"""
    training_dashboard.start_dashboard()

def generate_report():
    """Generate performance report"""
    return training_dashboard.generate_performance_report()

def main():
    """Main function to run the dashboard"""
    print("📊 Trinetra 2.0 Training Dashboard")
    print("=" * 60)
    
    try:
        start_dashboard()
    except KeyboardInterrupt:
        print("\n\n🛑 Dashboard interrupted by user")
        training_dashboard.stop_dashboard()
    except Exception as e:
        print(f"\n❌ Error in dashboard: {e}")
        training_dashboard.stop_dashboard()

if __name__ == "__main__":
    main() 