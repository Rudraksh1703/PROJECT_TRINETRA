# -*- coding: utf-8 -*-
"""
Advanced Dataset Generator for Trinetra 2.0
Features:
- 3-hour daily training sessions
- Increasingly complex datasets
- Multi-modal learning scenarios
- Progressive difficulty levels
- Real-time model improvement
- Maximum reward optimization
"""

import os
import json
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import pickle
import time
import threading
from collections import defaultdict
import matplotlib.pyplot as plt
import seaborn as sns

class ProgressiveDatasetGenerator:
    def __init__(self, session_duration_hours=3):
        """Initialize the progressive dataset generator"""
        self.session_duration = session_duration_hours * 3600  # Convert to seconds
        self.current_day = 1
        self.current_session = 1
        self.difficulty_level = 1
        self.max_difficulty = 10
        
        # Dataset storage
        self.dataset_folder = "Trinetra_Progressive_Datasets"
        self.ensure_dataset_folder()
        
        # Learning categories with progressive complexity
        self.learning_categories = {
            'emotion_detection': {
                'base_complexity': 1,
                'complexity_increase': 0.3,
                'max_complexity': 10,
                'scenarios': ['basic_emotions', 'mixed_emotions', 'micro_expressions', 'context_emotions', 'cultural_emotions']
            },
            'object_recognition': {
                'base_complexity': 1,
                'complexity_increase': 0.4,
                'max_complexity': 10,
                'scenarios': ['single_objects', 'multiple_objects', 'occluded_objects', 'abstract_objects', 'dynamic_objects']
            },
            'voice_commands': {
                'base_complexity': 1,
                'complexity_increase': 0.35,
                'max_complexity': 10,
                'scenarios': ['simple_commands', 'complex_commands', 'noisy_environment', 'accent_variations', 'context_commands']
            },
            'performance_analysis': {
                'base_complexity': 1,
                'complexity_increase': 0.5,
                'max_complexity': 10,
                'scenarios': ['basic_metrics', 'trend_analysis', 'predictive_analysis', 'multi_source_data', 'real_time_analysis']
            },
            'recommendations': {
                'base_complexity': 1,
                'complexity_increase': 0.45,
                'max_complexity': 10,
                'scenarios': ['basic_recommendations', 'personalized_recommendations', 'context_aware', 'multi_criteria', 'adaptive_recommendations']
            },
            'ai_chat': {
                'base_complexity': 1,
                'complexity_increase': 0.4,
                'max_complexity': 10,
                'scenarios': ['simple_queries', 'complex_queries', 'multi_turn_conversations', 'domain_specific', 'creative_tasks']
            },
            'math_solving': {
                'base_complexity': 1,
                'complexity_increase': 0.6,
                'max_complexity': 10,
                'scenarios': ['basic_math', 'algebra', 'calculus', 'statistics', 'advanced_mathematics']
            }
        }
        
        # Load existing progress
        self.load_progress()
        
        # Session tracking
        self.session_start_time = None
        self.session_data = []
        self.session_rewards = []
        
    def ensure_dataset_folder(self):
        """Create dataset folder if it doesn't exist"""
        if not os.path.exists(self.dataset_folder):
            os.makedirs(self.dataset_folder)
            print(f"Created dataset folder: {self.dataset_folder}")
    
    def load_progress(self):
        """Load existing progress data"""
        progress_file = os.path.join(self.dataset_folder, 'training_progress.json')
        if os.path.exists(progress_file):
            try:
                with open(progress_file, 'r') as f:
                    progress = json.load(f)
                self.current_day = progress.get('current_day', 1)
                self.current_session = progress.get('current_session', 1)
                self.difficulty_level = progress.get('difficulty_level', 1)
                print(f"Loaded progress: Day {self.current_day}, Session {self.current_session}, Difficulty {self.difficulty_level}")
            except Exception as e:
                print(f"Error loading progress: {e}")
    
    def save_progress(self):
        """Save current progress"""
        progress = {
            'current_day': self.current_day,
            'current_session': self.current_session,
            'difficulty_level': self.difficulty_level,
            'last_updated': datetime.now().isoformat()
        }
        
        progress_file = os.path.join(self.dataset_folder, 'training_progress.json')
        with open(progress_file, 'w') as f:
            json.dump(progress, f, indent=2)
    
    def calculate_complexity(self, category: str) -> float:
        """Calculate current complexity for a category"""
        cat_config = self.learning_categories[category]
        complexity = cat_config['base_complexity'] + (self.difficulty_level - 1) * cat_config['complexity_increase']
        return min(complexity, cat_config['max_complexity'])
    
    def generate_emotion_dataset(self, complexity: float) -> List[Dict]:
        """Generate emotion detection dataset with progressive complexity"""
        dataset = []
        num_samples = int(10 + complexity * 5)  # More samples for higher complexity
        
        emotions = ['happy', 'sad', 'angry', 'surprised', 'fearful', 'disgusted', 'neutral']
        
        for i in range(num_samples):
            if complexity < 3:
                # Basic emotions
                emotion = random.choice(emotions[:5])
                confidence = random.uniform(0.7, 0.95)
            elif complexity < 6:
                # Mixed emotions
                emotion = random.choice(emotions)
                confidence = random.uniform(0.5, 0.9)
                if random.random() < 0.3:
                    emotion += f"_{random.choice(emotions)}"  # Mixed emotion
            elif complexity < 9:
                # Complex emotions with context
                emotion = random.choice(emotions)
                confidence = random.uniform(0.3, 0.8)
                if random.random() < 0.5:
                    emotion += f"_{random.choice(emotions)}"
                # Add micro-expressions
                if random.random() < 0.4:
                    emotion += "_micro"
            else:
                # Expert level: cultural emotions, micro-expressions, context
                emotion = random.choice(emotions)
                confidence = random.uniform(0.2, 0.7)
                if random.random() < 0.6:
                    emotion += f"_{random.choice(emotions)}"
                if random.random() < 0.5:
                    emotion += "_micro"
                if random.random() < 0.3:
                    emotion += "_cultural"
            
            sample = {
                'type': 'emotion_detection',
                'emotion': emotion,
                'confidence': confidence,
                'complexity': complexity,
                'timestamp': datetime.now().isoformat(),
                'session_id': f"day_{self.current_day}_session_{self.current_session}",
                'expected_reward': self.calculate_expected_reward(complexity, confidence)
            }
            dataset.append(sample)
        
        return dataset
    
    def generate_object_dataset(self, complexity: float) -> List[Dict]:
        """Generate object recognition dataset with progressive complexity"""
        dataset = []
        num_samples = int(8 + complexity * 4)
        
        objects = ['phone', 'laptop', 'book', 'cup', 'chair', 'table', 'car', 'tree', 'person', 'animal']
        
        for i in range(num_samples):
            if complexity < 3:
                # Single objects
                object_name = random.choice(objects[:5])
                num_objects = 1
            elif complexity < 6:
                # Multiple objects
                object_name = random.choice(objects)
                num_objects = random.randint(1, 3)
            elif complexity < 9:
                # Complex scenarios
                object_name = random.choice(objects)
                num_objects = random.randint(1, 5)
                if random.random() < 0.4:
                    object_name += f"_{random.choice(objects)}"  # Object interaction
                # Add occlusion
                if random.random() < 0.3:
                    object_name += "_occluded"
            else:
                # Expert level: abstract objects, dynamic scenes
                object_name = random.choice(objects)
                num_objects = random.randint(1, 7)
                if random.random() < 0.5:
                    object_name += f"_{random.choice(objects)}"
                if random.random() < 0.4:
                    object_name += "_occluded"
                if random.random() < 0.3:
                    object_name += "_abstract"
                if random.random() < 0.2:
                    object_name += "_dynamic"
            
            sample = {
                'type': 'object_recognition',
                'object': object_name,
                'num_objects': num_objects,
                'complexity': complexity,
                'timestamp': datetime.now().isoformat(),
                'session_id': f"day_{self.current_day}_session_{self.current_session}",
                'expected_reward': self.calculate_expected_reward(complexity, num_objects)
            }
            dataset.append(sample)
        
        return dataset
    
    def generate_voice_dataset(self, complexity: float) -> List[Dict]:
        """Generate voice command dataset with progressive complexity"""
        dataset = []
        num_samples = int(12 + complexity * 3)
        
        commands = [
            'hello', 'goodbye', 'help', 'stop', 'start', 'analyze', 'recommend',
            'solve math problem', 'detect emotion', 'recognize object',
            'generate report', 'show performance', 'find courses'
        ]
        
        for i in range(num_samples):
            if complexity < 3:
                # Simple commands
                command = random.choice(commands[:6])
                noise_level = random.uniform(0.1, 0.3)
            elif complexity < 6:
                # Complex commands
                command = random.choice(commands)
                noise_level = random.uniform(0.2, 0.5)
                if random.random() < 0.3:
                    command += f" {random.choice(['urgently', 'carefully', 'quickly'])}"
            elif complexity < 9:
                # Very complex commands
                command = random.choice(commands)
                noise_level = random.uniform(0.3, 0.7)
                if random.random() < 0.5:
                    command += f" {random.choice(['urgently', 'carefully', 'quickly', 'precisely'])}"
                # Add accent variations
                if random.random() < 0.4:
                    command += "_accent"
            else:
                # Expert level: context-aware, multi-language
                command = random.choice(commands)
                noise_level = random.uniform(0.4, 0.8)
                if random.random() < 0.6:
                    command += f" {random.choice(['urgently', 'carefully', 'quickly', 'precisely', 'immediately'])}"
                if random.random() < 0.5:
                    command += "_accent"
                if random.random() < 0.3:
                    command += "_context"
                if random.random() < 0.2:
                    command += "_multilingual"
            
            sample = {
                'type': 'voice_commands',
                'command': command,
                'noise_level': noise_level,
                'complexity': complexity,
                'timestamp': datetime.now().isoformat(),
                'session_id': f"day_{self.current_day}_session_{self.current_session}",
                'expected_reward': self.calculate_expected_reward(complexity, 1 - noise_level)
            }
            dataset.append(sample)
        
        return dataset
    
    def generate_math_dataset(self, complexity: float) -> List[Dict]:
        """Generate math problem dataset with progressive complexity"""
        dataset = []
        num_samples = int(15 + complexity * 2)
        
        for i in range(num_samples):
            if complexity < 3:
                # Basic math
                problem = self.generate_basic_math()
            elif complexity < 6:
                # Algebra
                problem = self.generate_algebra_problem()
            elif complexity < 9:
                # Calculus
                problem = self.generate_calculus_problem()
            elif complexity < 12:
                # Advanced math
                problem = self.generate_advanced_math()
            else:
                # Expert level: research-level problems
                problem = self.generate_expert_math()
            
            sample = {
                'type': 'math_solving',
                'problem': problem,
                'complexity': complexity,
                'timestamp': datetime.now().isoformat(),
                'session_id': f"day_{self.current_day}_session_{self.current_session}",
                'expected_reward': self.calculate_expected_reward(complexity, len(problem) / 100)
            }
            dataset.append(sample)
        
        return dataset
    
    def generate_basic_math(self) -> str:
        """Generate basic math problems"""
        operations = ['+', '-', '*', '/']
        op = random.choice(operations)
        a = random.randint(1, 100)
        b = random.randint(1, 100)
        return f"{a} {op} {b}"
    
    def generate_algebra_problem(self) -> str:
        """Generate algebra problems"""
        problems = [
            "2x + 5 = 13",
            "3y - 7 = 8",
            "x^2 + 4x + 4 = 0",
            "2x + 3y = 12, x - y = 2"
        ]
        return random.choice(problems)
    
    def generate_calculus_problem(self) -> str:
        """Generate calculus problems"""
        problems = [
            "d/dx(x^2 + 3x + 1)",
            "∫(2x + 3)dx",
            "lim(x→0) sin(x)/x",
            "d/dx(e^x * sin(x))"
        ]
        return random.choice(problems)
    
    def generate_advanced_math(self) -> str:
        """Generate advanced math problems"""
        problems = [
            "∫∫(x^2 + y^2)dxdy",
            "∇²φ = 0",
            "∑(n=1 to ∞) 1/n^2",
            "det([[1,2,3],[4,5,6],[7,8,9]])"
        ]
        return random.choice(problems)
    
    def generate_expert_math(self) -> str:
        """Generate expert-level math problems"""
        problems = [
            "∫(x^2 * ln(x))dx",
            "∫(e^x * cos(x))dx", 
            "lim(x→∞) (1 + 1/x)^x",
            "∇²u = 0, u(0,y) = sin(y), u(x,0) = 0",
            "∑(n=1 to ∞) n^2/2^n",
            "det([[a,b,c],[d,e,f],[g,h,i]])",
            "∫∫∫(x^2 + y^2 + z^2)dxdydz",
            "∂u/∂t = α∇²u + f(x,t)"
        ]
        return random.choice(problems)
    
    def calculate_expected_reward(self, complexity: float, performance_factor: float) -> float:
        """Calculate expected reward based on complexity and performance"""
        base_reward = 10.0
        complexity_bonus = complexity * 2.0
        performance_bonus = performance_factor * 5.0
        return base_reward + complexity_bonus + performance_bonus
    
    def generate_daily_dataset(self) -> Dict:
        """Generate complete dataset for current day"""
        print(f"\n🎯 Generating Day {self.current_day} Dataset (Difficulty: {self.difficulty_level})")
        print("=" * 60)
        
        daily_dataset = {
            'day': self.current_day,
            'session': self.current_session,
            'difficulty_level': self.difficulty_level,
            'generated_at': datetime.now().isoformat(),
            'categories': {}
        }
        
        total_samples = 0
        
        for category, config in self.learning_categories.items():
            complexity = self.calculate_complexity(category)
            print(f"📊 Generating {category} dataset (complexity: {complexity:.1f})")
            
            if category == 'emotion_detection':
                dataset = self.generate_emotion_dataset(complexity)
            elif category == 'object_recognition':
                dataset = self.generate_object_dataset(complexity)
            elif category == 'voice_commands':
                dataset = self.generate_voice_dataset(complexity)
            elif category == 'math_solving':
                dataset = self.generate_math_dataset(complexity)
            else:
                # Generic dataset for other categories
                dataset = self.generate_generic_dataset(category, complexity)
            
            daily_dataset['categories'][category] = {
                'complexity': complexity,
                'samples': dataset,
                'expected_total_reward': sum(sample['expected_reward'] for sample in dataset)
            }
            
            total_samples += len(dataset)
            print(f"   ✅ Generated {len(dataset)} samples")
        
        daily_dataset['total_samples'] = total_samples
        daily_dataset['total_expected_reward'] = sum(
            cat['expected_total_reward'] for cat in daily_dataset['categories'].values()
        )
        
        print(f"\n🎉 Day {self.current_day} Dataset Complete!")
        print(f"📈 Total Samples: {total_samples}")
        print(f"🏆 Expected Total Reward: {daily_dataset['total_expected_reward']:.1f}")
        
        return daily_dataset
    
    def generate_generic_dataset(self, category: str, complexity: float) -> List[Dict]:
        """Generate generic dataset for other categories"""
        dataset = []
        num_samples = int(10 + complexity * 3)
        
        for i in range(num_samples):
            sample = {
                'type': category,
                'complexity': complexity,
                'timestamp': datetime.now().isoformat(),
                'session_id': f"day_{self.current_day}_session_{self.current_session}",
                'expected_reward': self.calculate_expected_reward(complexity, random.uniform(0.5, 1.0))
            }
            dataset.append(sample)
        
        return dataset
    
    def save_daily_dataset(self, dataset: Dict):
        """Save daily dataset to file"""
        filename = f"day_{self.current_day}_session_{self.current_session}_dataset.json"
        filepath = os.path.join(self.dataset_folder, filename)
        
        with open(filepath, 'w') as f:
            json.dump(dataset, f, indent=2)
        
        print(f"💾 Dataset saved: {filename}")
    
    def start_training_session(self):
        """Start a 3-hour training session"""
        print(f"\n🚀 Starting Day {self.current_day} Training Session {self.current_session}")
        print(f"⏰ Duration: {self.session_duration/3600:.1f} hours")
        print(f"🎯 Difficulty Level: {self.difficulty_level}")
        print("=" * 60)
        
        self.session_start_time = time.time()
        self.session_data = []
        self.session_rewards = []
        
        # Generate initial dataset
        daily_dataset = self.generate_daily_dataset()
        self.save_daily_dataset(daily_dataset)
        
        # Start session monitoring
        self.monitor_session(daily_dataset)
    
    def monitor_session(self, daily_dataset: Dict):
        """Monitor the training session and provide real-time feedback"""
        session_end_time = self.session_start_time + self.session_duration
        check_interval = 300  # Check every 5 minutes
        
        print(f"\n📊 Session Monitoring Active")
        print(f"⏰ Session ends at: {datetime.fromtimestamp(session_end_time).strftime('%H:%M:%S')}")
        print("=" * 60)
        
        while time.time() < session_end_time:
            current_time = time.time()
            elapsed = current_time - self.session_start_time
            remaining = session_end_time - current_time
            
            # Progress update
            progress_percent = (elapsed / self.session_duration) * 100
            print(f"\r⏳ Progress: {progress_percent:.1f}% | Remaining: {remaining/60:.1f} minutes", end="")
            
            # Generate additional data every 30 minutes
            if int(elapsed) % 1800 == 0 and elapsed > 0:
                self.generate_additional_data(daily_dataset)
            
            time.sleep(check_interval)
        
        print(f"\n\n✅ Session Complete!")
        self.end_session(daily_dataset)
    
    def generate_additional_data(self, daily_dataset: Dict):
        """Generate additional data during session"""
        print(f"\n🔄 Generating additional training data...")
        
        # Use current difficulty level for all new samples
        current_complexity = self.difficulty_level
        
        for category in daily_dataset['categories']:
            # Generate 5 additional samples per category with current complexity
            if category == 'emotion_detection':
                new_samples = self.generate_emotion_dataset(current_complexity)[:5]
            elif category == 'object_recognition':
                new_samples = self.generate_object_dataset(current_complexity)[:5]
            elif category == 'voice_commands':
                new_samples = self.generate_voice_dataset(current_complexity)[:5]
            elif category == 'math_solving':
                new_samples = self.generate_math_dataset(current_complexity)[:5]
            else:
                new_samples = self.generate_generic_dataset(category, current_complexity)[:5]
            
            # Ensure all new samples have the current complexity
            for sample in new_samples:
                sample['complexity'] = current_complexity
            
            daily_dataset['categories'][category]['samples'].extend(new_samples)
            daily_dataset['categories'][category]['expected_total_reward'] += sum(
                sample['expected_reward'] for sample in new_samples
            )
        
        # Update total counts
        daily_dataset['total_samples'] = sum(
            len(cat['samples']) for cat in daily_dataset['categories'].values()
        )
        daily_dataset['total_expected_reward'] = sum(
            cat['expected_total_reward'] for cat in daily_dataset['categories'].values()
        )
        
        print(f"📈 Added {len(daily_dataset['categories']) * 5} new samples with complexity {current_complexity:.1f}")
    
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
    
    def generate_session_report(self, daily_dataset: Dict):
        """Generate detailed session report"""
        report = {
            'session_info': {
                'day': self.current_day - 1 if self.current_session == 1 else self.current_day,
                'session': self.current_session - 1 if self.current_session == 1 else self.current_session,
                'difficulty_level': self.difficulty_level,
                'duration_hours': self.session_duration / 3600,
                'total_samples': daily_dataset['total_samples'],
                'total_expected_reward': daily_dataset['total_expected_reward']
            },
            'category_performance': {},
            'recommendations': []
        }
        
        for category, data in daily_dataset['categories'].items():
            report['category_performance'][category] = {
                'samples': len(data['samples']),
                'complexity': data['complexity'],
                'expected_reward': data['expected_total_reward'],
                'avg_reward_per_sample': data['expected_total_reward'] / len(data['samples'])
            }
        
        # Generate recommendations
        if self.difficulty_level < 5:
            report['recommendations'].append("Continue with current difficulty progression")
        elif self.difficulty_level < 8:
            report['recommendations'].append("Consider increasing complexity more rapidly")
        else:
            report['recommendations'].append("Focus on optimizing high-complexity scenarios")
        
        # Save report
        report_filename = f"session_report_day_{report['session_info']['day']}_session_{report['session_info']['session']}.json"
        report_filepath = os.path.join(self.dataset_folder, report_filename)
        
        with open(report_filepath, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📋 Session report saved: {report_filename}")
    
    def get_training_stats(self) -> Dict:
        """Get overall training statistics"""
        stats = {
            'current_day': self.current_day,
            'current_session': self.current_session,
            'difficulty_level': self.difficulty_level,
            'total_sessions_completed': (self.current_day - 1) + (self.current_session - 1),
            'max_difficulty': self.max_difficulty,
            'progress_percentage': (self.difficulty_level / self.max_difficulty) * 100
        }
        
        return stats

# Global dataset generator instance
dataset_generator = ProgressiveDatasetGenerator()

def start_daily_training():
    """Start the daily training session"""
    dataset_generator.start_training_session()

def get_training_progress():
    """Get current training progress"""
    return dataset_generator.get_training_stats()

def main():
    """Main function to run the dataset generator"""
    print("🤖 Trinetra 2.0 Progressive Dataset Generator")
    print("=" * 60)
    
    # Show current progress
    stats = get_training_progress()
    print(f"📊 Current Progress:")
    print(f"   Day: {stats['current_day']}")
    print(f"   Session: {stats['current_session']}")
    print(f"   Difficulty Level: {stats['difficulty_level']}")
    print(f"   Progress: {stats['progress_percentage']:.1f}%")
    
    # Start training session
    start_daily_training()

if __name__ == "__main__":
    main() 