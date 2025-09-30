#!/bin/bash
# Quick start script for Jaeger validation testing

echo "🚀 Starting Jaeger OTLP Validation Test"
echo "=" * 40

# Start Jaeger
echo "📦 Starting Jaeger container..."
docker-compose -f jaeger-setup.yml up -d

# Wait for Jaeger to be ready
echo "⏳ Waiting for Jaeger to start..."
sleep 5

# Check if Jaeger is running
if curl -s http://localhost:16686 > /dev/null; then
    echo "✅ Jaeger is running at http://localhost:16686"
else
    echo "❌ Jaeger not responding, check Docker"
    exit 1
fi

echo ""
echo "🧪 Ready to run validation test!"
echo "Run: python3 test_jaeger_validation.py"
echo ""
echo "📋 Manual testing steps:"
echo "1. Install OpenTelemetry: pip install opentelemetry-api opentelemetry-sdk opentelemetry-exporter-otlp"
echo "2. Run test script: python3 test_jaeger_validation.py"
echo "3. Open Jaeger UI: http://localhost:16686"
echo "4. Compare traces between strands-agents-v136 and strands-agents-v137"
echo ""
echo "🛑 To stop: docker-compose -f jaeger-setup.yml down"
