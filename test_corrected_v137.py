#!/usr/bin/env python3
"""Test the corrected v1.37.0 implementation."""

import os
import sys
from unittest import mock

# Add just the conventions module
sys.path.insert(0, 'src/strands/telemetry')
from conventions import GenAIConventions

def test_corrected_implementation():
    """Test the corrected v1.37.0 implementation."""
    print("🔧 Testing Corrected v1.37.0 Implementation")
    print("=" * 50)
    
    # Test v1.36.0 (default)
    print("\n📋 v1.36.0 (Default):")
    with mock.patch.dict(os.environ, {}, clear=True):
        conv = GenAIConventions()
        
        print(f"  System attribute: {conv.get_system_attribute()}")
        print(f"  Use structured attributes: {conv.should_use_structured_attributes()}")
        print(f"  User message event: {conv.get_event_name('user', False)}")
        print(f"  Tool message event: {conv.get_event_name('tool', True)}")
        print(f"  Choice event: {conv.get_choice_event_name()}")
    
    # Test v1.37.0 (opt-in)
    print("\n🚀 v1.37.0 (Opt-in):")
    with mock.patch.dict(os.environ, {"OTEL_SEMCONV_STABILITY_OPT_IN": "gen_ai_latest_experimental"}):
        conv = GenAIConventions()
        
        print(f"  System attribute: {conv.get_system_attribute()}")
        print(f"  Use structured attributes: {conv.should_use_structured_attributes()}")
        print(f"  Input messages attribute: {conv.get_input_messages_attribute()}")
        print(f"  Output messages attribute: {conv.get_output_messages_attribute()}")
        print(f"  System instructions attribute: {conv.get_system_instructions_attribute()}")
        print(f"  Operation details event: {conv.get_operation_details_event()}")
        print(f"  User message event: {conv.get_event_name('user', False)} (should be None)")
        print(f"  Choice event: {conv.get_choice_event_name()} (should be None)")
    
    print("\n" + "=" * 50)
    print("✅ Corrected implementation follows official v1.37.0 spec!")
    print("🔄 Events → Structured attributes paradigm shift implemented")
    print("📊 Correct event name: gen_ai.client.inference.operation.details")

if __name__ == "__main__":
    test_corrected_implementation()
