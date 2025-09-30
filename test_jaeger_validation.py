#!/usr/bin/env python3
"""Test script to send traces to Jaeger showing v1.36.0 vs v1.37.0 differences."""

import os
import time
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource

def setup_telemetry(service_name: str):
    """Set up OpenTelemetry with OTLP exporter to Jaeger."""
    resource = Resource.create({"service.name": service_name})
    
    provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(provider)
    
    # OTLP exporter to Jaeger
    otlp_exporter = OTLPSpanExporter(
        endpoint="http://localhost:4317",
        insecure=True
    )
    
    span_processor = BatchSpanProcessor(otlp_exporter)
    provider.add_span_processor(span_processor)
    
    return trace.get_tracer(__name__)

def simulate_strands_v136():
    """Simulate Strands telemetry with v1.36.0 conventions."""
    print("📋 Sending v1.36.0 traces to Jaeger...")
    
    tracer = setup_telemetry("strands-agents-v136")
    
    with tracer.start_as_current_span("chat") as span:
        # v1.36.0 attributes
        span.set_attribute("gen_ai.system", "strands-agents")
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.request.model", "claude-3-sonnet")
        
        # v1.36.0 events
        span.add_event("gen_ai.user.message", {
            "content": '{"text": "What is the weather in Paris?"}'
        })
        
        time.sleep(0.1)  # Simulate processing
        
        span.add_event("gen_ai.choice", {
            "message": "The weather in Paris is sunny, 22°C",
            "finish_reason": "stop"
        })
        
        # Tool usage
        with tracer.start_as_current_span("execute_tool weather") as tool_span:
            tool_span.set_attribute("gen_ai.system", "strands-agents")
            tool_span.set_attribute("gen_ai.operation.name", "execute_tool")
            tool_span.set_attribute("gen_ai.tool.name", "weather")
            
            tool_span.add_event("gen_ai.tool.message", {
                "role": "tool",
                "content": '{"result": "sunny, 22°C"}',
                "id": "tool_123"
            })

def simulate_strands_v137():
    """Simulate Strands telemetry with v1.37.0 conventions."""
    print("🚀 Sending v1.37.0 traces to Jaeger...")
    
    tracer = setup_telemetry("strands-agents-v137")
    
    with tracer.start_as_current_span("chat") as span:
        # v1.37.0 attributes
        span.set_attribute("gen_ai.provider.name", "strands-agents")
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.request.model", "claude-3-sonnet")
        
        # v1.37.0 events - all use the same consolidated event name
        span.add_event("event.gen_ai.client.inference.operation.details", {
            "content": '{"text": "What is the weather in Paris?"}'
        })
        
        time.sleep(0.1)  # Simulate processing
        
        span.add_event("event.gen_ai.client.inference.operation.details", {
            "message": "The weather in Paris is sunny, 22°C",
            "finish_reason": "stop"
        })
        
        # Tool usage
        with tracer.start_as_current_span("execute_tool weather") as tool_span:
            tool_span.set_attribute("gen_ai.provider.name", "strands-agents")
            tool_span.set_attribute("gen_ai.operation.name", "execute_tool")
            tool_span.set_attribute("gen_ai.tool.name", "weather")
            
            tool_span.add_event("event.gen_ai.client.inference.operation.details", {
                "role": "tool",
                "content": '{"result": "sunny, 22°C"}',
                "id": "tool_123"
            })

def main():
    """Run the Jaeger validation test."""
    print("🔬 Jaeger OTLP Validation Test")
    print("=" * 40)
    print("Make sure Jaeger is running:")
    print("  docker-compose -f jaeger-setup.yml up -d")
    print("  Then visit: http://localhost:16686")
    print()
    
    try:
        # Send v1.36.0 traces
        simulate_strands_v136()
        time.sleep(1)
        
        # Send v1.37.0 traces  
        simulate_strands_v137()
        time.sleep(2)  # Allow traces to be exported
        
        print("\n✅ Traces sent to Jaeger!")
        print("🔍 Check Jaeger UI at http://localhost:16686")
        print("📊 Compare services:")
        print("  • strands-agents-v136 (old conventions)")
        print("  • strands-agents-v137 (new conventions)")
        print("\n🎯 Look for differences in:")
        print("  • Span attributes: gen_ai.system vs gen_ai.provider.name")
        print("  • Event names: specific events vs consolidated event")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure Jaeger is running and OpenTelemetry is installed")

if __name__ == "__main__":
    main()
