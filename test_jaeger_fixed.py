#!/usr/bin/env python3
"""Fixed test script to send both v1.36.0 and v1.37.0 traces to Jaeger."""

import time
import uuid
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource

def send_v136_traces():
    """Send v1.36.0 traces."""
    print("📋 Sending v1.36.0 traces...")
    
    # Create dedicated provider for v1.36.0
    resource = Resource.create({
        "service.name": "strands-agents-v136",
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
        
        # v1.36.0 events
        span.add_event("gen_ai.user.message", {
            "content": "What is the weather in Paris?"
        })
        
        time.sleep(0.1)
        
        span.add_event("gen_ai.choice", {
            "message": "The weather in Paris is sunny, 22°C",
            "finish_reason": "stop"
        })
        
        # Tool span
        with tracer.start_as_current_span("execute_tool") as tool_span:
            tool_span.set_attribute("gen_ai.system", "strands-agents")
            tool_span.set_attribute("gen_ai.operation.name", "execute_tool")
            tool_span.set_attribute("gen_ai.tool.name", "weather")
            
            tool_span.add_event("gen_ai.tool.message", {
                "role": "tool",
                "content": "sunny, 22°C"
            })
    
    # Force export
    provider.force_flush(timeout_millis=5000)

def send_v137_traces():
    """Send v1.37.0 traces."""
    print("🚀 Sending v1.37.0 traces...")
    
    # Create dedicated provider for v1.37.0
    resource = Resource.create({
        "service.name": "strands-agents-v137",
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
        
        # v1.37.0 events - all use consolidated event name
        span.add_event("event.gen_ai.client.inference.operation.details", {
            "content": "What is the weather in Paris?"
        })
        
        time.sleep(0.1)
        
        span.add_event("event.gen_ai.client.inference.operation.details", {
            "message": "The weather in Paris is sunny, 22°C",
            "finish_reason": "stop"
        })
        
        # Tool span
        with tracer.start_as_current_span("execute_tool") as tool_span:
            tool_span.set_attribute("gen_ai.provider.name", "strands-agents")
            tool_span.set_attribute("gen_ai.operation.name", "execute_tool")
            tool_span.set_attribute("gen_ai.tool.name", "weather")
            
            tool_span.add_event("event.gen_ai.client.inference.operation.details", {
                "role": "tool",
                "content": "sunny, 22°C"
            })
    
    # Force export
    provider.force_flush(timeout_millis=5000)

def main():
    """Run both trace scenarios."""
    print("🔬 Fixed Jaeger Validation Test")
    print("=" * 40)
    
    # Send v1.36.0 traces
    send_v136_traces()
    time.sleep(2)
    
    # Send v1.37.0 traces
    send_v137_traces()
    time.sleep(3)
    
    print("\n✅ Both trace sets sent!")
    print("🔍 Check Jaeger UI: http://localhost:16686")
    print("📊 You should now see both services:")
    print("  • strands-agents-v136")
    print("  • strands-agents-v137")

if __name__ == "__main__":
    main()
