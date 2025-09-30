"""Tests for OpenTelemetry GenAI v1.37.0 semantic conventions support."""

import json
import os
from unittest import mock

import pytest
from opentelemetry.trace import SpanKind

from strands.telemetry.tracer import Tracer


@pytest.fixture
def mock_tracer():
    with mock.patch("strands.telemetry.tracer.trace_api.get_tracer") as mock_get_tracer:
        mock_tracer = mock.MagicMock()
        mock_get_tracer.return_value = mock_tracer
        yield mock_tracer


@pytest.fixture
def mock_span():
    mock_span = mock.MagicMock()
    return mock_span


def test_v136_default_behavior(mock_tracer, mock_span):
    """Test that v1.36.0 conventions are used by default."""
    mock_tracer.start_span.return_value = mock_span
    
    with mock.patch.dict(os.environ, {}, clear=True):
        tracer = Tracer()
        messages = [{"role": "user", "content": [{"text": "Hello"}]}]
        model_id = "test-model"
        
        span = tracer.start_model_invoke_span(messages=messages, model_id=model_id)
        
        # Should use v1.36.0 attribute name
        mock_span.set_attribute.assert_any_call("gen_ai.system", "strands-agents")
        # Should use v1.36.0 event name
        mock_span.add_event.assert_called_with(
            "gen_ai.user.message", attributes={"content": json.dumps(messages[0]["content"])}
        )


def test_v137_opt_in_behavior(mock_tracer, mock_span):
    """Test that v1.37.0 conventions are used when opted in."""
    mock_tracer.start_span.return_value = mock_span
    
    with mock.patch.dict(os.environ, {"OTEL_SEMCONV_STABILITY_OPT_IN": "gen_ai_latest_experimental"}, clear=True):
        tracer = Tracer()
        messages = [{"role": "user", "content": [{"text": "Hello"}]}]
        model_id = "test-model"
        
        span = tracer.start_model_invoke_span(messages=messages, model_id=model_id)
        
        # Should use v1.37.0 attribute name
        mock_span.set_attribute.assert_any_call("gen_ai.provider.name", "strands-agents")
        # Should use v1.37.0 event name
        mock_span.add_event.assert_called_with(
            "event.gen_ai.client.inference.operation.details", attributes={"content": json.dumps(messages[0]["content"])}
        )


def test_v137_choice_events(mock_span):
    """Test that choice events use v1.37.0 names when opted in."""
    with mock.patch.dict(os.environ, {"OTEL_SEMCONV_STABILITY_OPT_IN": "gen_ai_latest_experimental"}, clear=True):
        tracer = Tracer()
        message = {"content": [{"text": "Response"}]}
        usage = {"inputTokens": 10, "outputTokens": 20, "totalTokens": 30}
        stop_reason = "end_turn"
        
        tracer.end_model_invoke_span(mock_span, message, usage, stop_reason)
        
        # Should use v1.37.0 event name for choice
        mock_span.add_event.assert_called_with(
            "event.gen_ai.client.inference.operation.details",
            attributes={"message": json.dumps(message["content"]), "finish_reason": "end_turn"},
        )


def test_mixed_environment_variable(mock_tracer, mock_span):
    """Test that v1.37.0 is detected in comma-separated env var."""
    mock_tracer.start_span.return_value = mock_span
    
    with mock.patch.dict(os.environ, {"OTEL_SEMCONV_STABILITY_OPT_IN": "other_flag,gen_ai_latest_experimental,another"}, clear=True):
        tracer = Tracer()
        messages = [{"role": "user", "content": [{"text": "Hello"}]}]
        
        span = tracer.start_model_invoke_span(messages=messages, model_id="test-model")
        
        # Should use v1.37.0 attribute name
        mock_span.set_attribute.assert_any_call("gen_ai.provider.name", "strands-agents")
