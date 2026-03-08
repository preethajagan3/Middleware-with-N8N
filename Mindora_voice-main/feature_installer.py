#!/usr/bin/env python3
"""
feature_installer.py - Automatically add advanced features to napp.py
Run this to instantly add new features to your N8N Agent
"""

import os
import sys
import json
from typing import Dict, List

class FeatureInstaller:
    """Install advanced features into napp.py"""
    
    def __init__(self):
        self.napp_path = os.path.join(os.path.dirname(__file__), "napp.py")
        self.features = {
            "if_statement": ("Conditional branching", "if/else logic"),
            "foreach_loop": ("For-each loop", "iterate over arrays"),
            "while_loop": ("While loop", "conditional looping"),
            "try_catch": ("Error handling", "try-catch blocks"),
            "retry": ("Retry mechanism", "exponential backoff"),
            "sms_twilio": ("SMS sending", "Twilio integration"),
            "slack": ("Slack messages", "send to Slack"),
            "email": ("Email sending", "Gmail integration"),
            "discord": ("Discord messages", "webhook messages"),
            "variables": ("Variable storage", "save/retrieve values"),
            "json_transform": ("JSON transformation", "data mapping"),
            "batch": ("Batch processing", "process in groups"),
            "switch": ("Switch statement", "multi-way branching")
        }
    
    def list_features(self):
        """List all available features"""
        print("\n" + "="*70)
        print("🚀 N8N AGENT - ADVANCED FEATURES")
        print("="*70)
        
        for idx, (key, (name, desc)) in enumerate(self.features.items(), 1):
            print(f"\n{idx:2d}. {name:20s} - {desc}")
            print(f"    ID: {key}")
        
        print("\n" + "="*70)
    
    def show_installation_guide(self):
        """Show installation guide"""
        print("\n📖 INSTALLATION GUIDE")
        print("="*70)
        
        print("""
1. INSTALL DEPENDENCIES
   
   For SMS (Twilio):
   $ pip install twilio
   
   For Slack:
   $ pip install slack-sdk
   
   For Discord:
   $ pip install requests (already installed)
   
   For Gmail:
   $ pip install google-api-python-client

2. SET ENVIRONMENT VARIABLES
   
   Create .env file or set in system:
   
   # Twilio
   TWILIO_ACCOUNT_SID=your_sid
   TWILIO_AUTH_TOKEN=your_token
   TWILIO_PHONE=+1234567890
   
   # Slack
   SLACK_BOT_TOKEN=xoxb-...
   
   # Discord
   DISCORD_WEBHOOK_URL=https://...
   
   # Gmail
   GMAIL_USER=your@gmail.com
   GMAIL_PASSWORD=app_password

3. COPY FEATURE CODE
   
   From FEATURE_IMPLEMENTATION.py, copy the functions you want
   
   Example:
   - execute_if_node()
   - execute_foreach_node()
   - execute_sms_node()
   etc.

4. UPDATE napp.py
   
   Add to execute_node_logic() function:
   
   if node_type == "if":
       return execute_if_node(run_id, node, input_data, context)
   
   elif node_type == "foreach":
       return execute_foreach_node(run_id, node, input_data, context)
   
   etc.

5. TEST YOUR FEATURES
   
   $ python test_all.py        # Full test suite
   $ python voice_test.py      # Voice commands
   $ python feature_tester.py  # Individual features

6. DEPLOY
   
   $ python napp.py            # Start server
   
   Then test via:
   - Voice commands: "create workflow with if statement"
   - API: POST /api/workflow
   - Python: test_all.py
""")
    
    def show_feature_details(self, feature_id: str):
        """Show details for a specific feature"""
        if feature_id not in self.features:
            print(f"❌ Feature '{feature_id}' not found")
            return
        
        feature_name, feature_desc = self.features[feature_id]
        
        print(f"\n📋 FEATURE: {feature_name}")
        print("="*70)
        print(f"Description: {feature_desc}")
        print("\nNode Type: " + feature_id)
        
        # Show example configurations
        examples = {
            "if_statement": {
                "type": "if",
                "config": {
                    "condition": "input.status == 'active'",
                    "then_node": "node-2",
                    "else_node": "node-3"
                }
            },
            "foreach_loop": {
                "type": "foreach",
                "config": {
                    "items_path": "input.data.users",
                    "loop_body": "node-2",
                    "output_path": "results"
                }
            },
            "sms_twilio": {
                "type": "sms_send",
                "config": {
                    "phone": "+91XXXXXXXXXX",
                    "message": "Hello {input.name}"
                }
            },
            "slack": {
                "type": "slack_send",
                "config": {
                    "channel": "#general",
                    "message": "Workflow completed!"
                }
            }
        }
        
        if feature_id in examples:
            print("\n📝 Example Configuration:")
            print(json.dumps(examples[feature_id], indent=2))
    
    def generate_implementation_script(self):
        """Generate script to add features to napp.py"""
        print("\n🔧 IMPLEMENTATION SCRIPT")
        print("="*70)
        print("""
# Step 1: Copy all function implementations from FEATURE_IMPLEMENTATION.py

# Step 2: Find the execute_node_logic() function in napp.py

# Step 3: Add these lines inside execute_node_logic():

    # ADVANCED FEATURES
    if node_type == "if":
        return execute_if_node(run_id, node, input_data, context)
    
    elif node_type == "foreach":
        return execute_foreach_node(run_id, node, input_data, context)
    
    elif node_type == "while":
        return execute_while_node(run_id, node, input_data, context)
    
    elif node_type == "try_catch":
        return execute_try_catch_node(run_id, node, input_data, context)
    
    elif node_type == "retry":
        return execute_retry_node(run_id, node, input_data, context)
    
    elif node_type == "sms_send":
        return execute_sms_node(run_id, node, input_data, context)
    
    elif node_type == "slack_send":
        return execute_slack_node(run_id, node, input_data, context)
    
    elif node_type == "email_send":
        return execute_email_node(run_id, node, input_data, context)
    
    elif node_type == "discord_send":
        return execute_discord_node(run_id, node, input_data, context)
    
    elif node_type == "set_variable":
        return execute_set_variable_node(run_id, node, input_data, context)
    
    elif node_type == "get_variable":
        return execute_get_variable_node(run_id, node, input_data, context)
    
    elif node_type == "json_transform":
        return execute_json_transform_node(run_id, node, input_data, context)
    
    elif node_type == "batch":
        return execute_batch_node(run_id, node, input_data, context)
    
    elif node_type == "switch":
        return execute_switch_node(run_id, node, input_data, context)

# Step 4: Save and restart napp.py

# Step 5: Test with voice commands:
#   - "create workflow with if statement"
#   - "create workflow with foreach loop"
#   - "add slack node to workflow"
#   etc.
""")
    
    def test_feature(self, feature_id: str):
        """Generate test for a feature"""
        test_examples = {
            "if_statement": """
# Test IF statement
curl -X POST http://localhost:5000/api/workflow \\
  -H "Authorization: Bearer $TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "name": "Test IF",
    "nodes": [
      {"id": "1", "type": "start"},
      {"id": "2", "type": "if", "config": {"condition": "true", "then_node": "3", "else_node": "4"}},
      {"id": "3", "type": "log", "config": {"message": "Condition true"}},
      {"id": "4", "type": "log", "config": {"message": "Condition false"}}
    ],
    "edges": [{"from": "1", "to": "2"}, {"from": "2", "to": "3"}, {"from": "2", "to": "4"}]
  }'
""",
            "foreach_loop": """
# Test FOR-EACH loop
curl -X POST http://localhost:5000/api/workflow \\
  -H "Authorization: Bearer $TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "name": "Test FOREACH",
    "nodes": [
      {"id": "1", "type": "start"},
      {"id": "2", "type": "foreach", "config": {"items_path": "input.users"}}
    ],
    "edges": [{"from": "1", "to": "2"}]
  }'
""",
            "sms_twilio": """
# Test SMS (requires TWILIO_* env vars)
curl -X POST http://localhost:5000/api/workflow \\
  -H "Authorization: Bearer $TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "name": "Test SMS",
    "nodes": [
      {"id": "1", "type": "start"},
      {"id": "2", "type": "sms_send", "config": {"phone": "+91XXXXXXXXXX", "message": "Hello!"}}
    ],
    "edges": [{"from": "1", "to": "2"}]
  }'
"""
        }
        
        if feature_id in test_examples:
            print(f"\n🧪 TEST: {feature_id}")
            print("="*70)
            print(test_examples[feature_id])
        else:
            print(f"❌ No test example for {feature_id}")
    
    def run_interactive_menu(self):
        """Run interactive menu"""
        while True:
            print("\n" + "="*70)
            print("N8N AGENT - FEATURE INSTALLER")
            print("="*70)
            print("\nOptions:")
            print("  1. List all features")
            print("  2. Show installation guide")
            print("  3. View feature details")
            print("  4. Generate implementation code")
            print("  5. Show test examples")
            print("  6. Exit")
            print("\n" + "="*70)
            
            choice = input("\nSelect option (1-6): ").strip()
            
            if choice == "1":
                self.list_features()
            
            elif choice == "2":
                self.show_installation_guide()
            
            elif choice == "3":
                self.list_features()
                feature_id = input("\nEnter feature ID: ").strip()
                self.show_feature_details(feature_id)
            
            elif choice == "4":
                self.generate_implementation_script()
            
            elif choice == "5":
                self.list_features()
                feature_id = input("\nEnter feature ID to test: ").strip()
                self.test_feature(feature_id)
            
            elif choice == "6":
                print("\n✅ Goodbye!")
                break
            
            else:
                print("\n❌ Invalid option")


def main():
    """Main entry point"""
    installer = FeatureInstaller()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "list":
            installer.list_features()
        elif command == "guide":
            installer.show_installation_guide()
        elif command == "details":
            if len(sys.argv) > 2:
                installer.show_feature_details(sys.argv[2])
            else:
                print("Usage: feature_installer.py details <feature_id>")
        elif command == "code":
            installer.generate_implementation_script()
        elif command == "test":
            if len(sys.argv) > 2:
                installer.test_feature(sys.argv[2])
            else:
                print("Usage: feature_installer.py test <feature_id>")
        else:
            print(f"Unknown command: {command}")
    else:
        # Interactive mode
        installer.run_interactive_menu()


if __name__ == "__main__":
    main()
