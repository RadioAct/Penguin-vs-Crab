#!/usr/bin/env python3
"""
Training script for RL AI agent using Stable-Baselines3 PPO.
"""

import os
from stable_baselines3 import PPO
from rl_env import BattleEnv


def main():
    """Main training function."""
    print("Starting RL AI training...")
    
    # Create environment
    env = BattleEnv(visualize=True)
    
    # Create model
    model = PPO(
        "MlpPolicy",
        env,
        verbose=1,
        learning_rate=3e-4,
        n_steps=2048,
        batch_size=64,
        n_epochs=10,
        gamma=0.99,
        gae_lambda=0.95,
        clip_range=0.2,
        ent_coef=0.1,
        vf_coef=0.5,
        max_grad_norm=0.5,
        tensorboard_log=None
    )
    
    # Training parameters
    total_timesteps = 200000
    
    print(f"Training for {total_timesteps} timesteps...")
    print("Press Ctrl+C to stop training early")
    print("Watch the training window for ghost trajectory visualization!")
    
    try:
        # Train the model (rendering happens automatically in the environment)
        model.learn(
            total_timesteps=total_timesteps,
            progress_bar=False
        )
        
        # Save the trained model
        model_path = "models/rl_ai_model"
        model.save(model_path)
        print(f"Model saved to {model_path}")
        
        # Test the trained model
        print("\nTesting trained model...")
        obs, _ = env.reset()
        for i in range(10):
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, _ = env.step(action)
            print(f"Test {i+1}: Action={action}, Reward={reward:.1f}")
            if terminated or truncated:
                obs, _ = env.reset()
        
    except KeyboardInterrupt:
        print("\nTraining interrupted by user")
        # Save partial model
        model_path = "models/rl_ai_model_partial"
        model.save(model_path)
        print(f"Partial model saved to {model_path}")
    
    finally:
        env.close()
        print("Training completed!")


if __name__ == "__main__":
    main()
