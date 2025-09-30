#!/usr/bin/env python3
"""Corrected test script showing actual v1.37.0 vs v1.36.0 differences."""

import time
import json
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource

def send_v136_traces():
    """Send v1.36.0 traces with events."""
    print("📋 Sending v1.36.0 traces (events-based)...")
    
    resource = Resource.create({
        "service.name": "strands-agents-v136-corrected",
        "service.version": "1.36.0"
    })
    
    provider = TracerProvider(resource=resource)
    otlp_exporter = OTLPSpanExporter(endpoint="http://localhost:4317", insecure=True)
    provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
    
    tracer = provider.get_tracer(__name__)
    
    with tracer.start_as_current_span("chat") as span:
        # v1.36.0 attributes
        span.set_attribute("gen_ai.system", "strands-agents")
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.request.model", "claude-3-sonnet")
        
        # v1.36.0 events (multiple specific events)
        span.add_event("gen_ai.user.message", {
            "content": json.dumps([{"text": "What is the weather in Paris?"}])
        })
        
        time.sleep(0.1)
        
        span.add_event("gen_ai.choice", {
            "message": json.dumps([{"text": "The weather in Paris is sunny, 22°C"}]),
            "finish_reason": "stop"
        })
        
        # Tool span with events
        with tracer.start_as_current_span("execute_tool") as tool_span:
            tool_span.set_attribute("gen_ai.system", "strands-agents")
            tool_span.set_attribute("gen_ai.operation.name", "execute_tool")
            tool_span.set_attribute("gen_ai.tool.name", "weather")
            
            tool_span.add_event("gen_ai.tool.message", {
                "role": "tool",
                "content": json.dumps({"result": "sunny, 22°C"})
            })
    
    provider.force_flush(timeout_millis=5000)

def send_v137_traces():
    """Send v1.37.0 traces with structured attributes."""
    print("🚀 Sending v1.37.0 traces (structured attributes)...")
    
    resource = Resource.create({
        "service.name": "strands-agents-v137-corrected",
        "service.version": "1.37.0"
    })
    
    provider = TracerProvider(resource=resource)
    otlp_exporter = OTLPSpanExporter(endpoint="http://localhost:4317", insecure=True)
    provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
    
    tracer = provider.get_tracer(__name__)
    
    with tracer.start_as_current_span("chat") as span:
        # v1.37.0 attributes
        span.set_attribute("gen_ai.provider.name", "strands-agents")
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.request.model", "claude-3-sonnet")
        
        # v1.37.0 structured input messages attribute
        input_messages = [{
            "role": "user",
            "parts": [{
                "type": "text",
                "content": "What is the weather in Paris?"
            }]
        }]
        span.set_attribute("gen_ai.input.messages", json.dumps(input_messages))
        
        time.sleep(0.1)
        
        # v1.37.0 structured output messages attribute
        output_messages = [{
            "role": "assistant",
            "parts": [{
                "type": "text",
                "content": "The weather in Paris is sunny, 22°C"
            }],
            "finish_reason": "stop"
        }]
        span.set_attribute("gen_ai.output.messages", json.dumps(output_messages))
        
        # v1.37.0 operation details event (single consolidated event)
        span.add_event("gen_ai.client.inference.operation.details", {
            "message": "The weather in Paris is sunny, 22°C",
            "finish_reason": "stop"
        })
        
        # Tool span with structured approach
        with tracer.start_as_current_span("execute_tool") as tool_span:
            tool_span.set_attribute("gen_ai.provider.name", "strands-agents")
            tool_span.set_attribute("gen_ai.operation.name", "execute_tool")
            tool_span.set_attribute("gen_ai.tool.name", "weather")
            
            # v1.37.0: Operation details event instead of tool.message
            tool_span.add_event("gen_ai.client.inference.operation.details", {
                "role": "tool",
                "content": json.dumps({"result": "sunny, 22°C"})
            })
    
    provider.force_flush(timeout_millis=5000)

def main():
    """Run the corrected validation test."""
    print("🔬 Corrected Jaeger Validation Test")
    print("Shows actual v1.36.0 vs v1.37.0 differences per official spec")
    print("=" * 60)
    
    # Send v1.36.0 traces
    send_v136_traces()
    time.sleep(2)
    
    # Send v1.37.0 traces
    send_v137_traces()
    time.sleep(3)
    
    print("\n✅ Corrected traces sent!")
    print("🔍 Check Jaeger UI: http://localhost:16686")
    print("\n📊 Compare services:")
    print("  • strands-agents-v136-corrected (events-based)")
    print("  • strands-agents-v137-corrected (structured attributes)")
    print("\n🎯 Key differences to look for:")
    print("  • Attributes: gen_ai.system vs gen_ai.provider.name")
    print("  • v1.36.0: Multiple events (gen_ai.user.message, gen_ai.choice, etc.)")
    print("  • v1.37.0: Structured attributes (gen_ai.input.messages, gen_ai.output.messages)")
    print("  • v1.37.0: Single event type (gen_ai.client.inference.operation.details)")

if __name__ == "__main__":
    main()
