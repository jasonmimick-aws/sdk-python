"""OpenTelemetry GenAI semantic conventions version manager."""

import os
from typing import Dict


class GenAIConventions:
    """Manages OpenTelemetry GenAI semantic conventions versioning."""
    
    def __init__(self):
        """Initialize with environment variable detection."""
        env_var = os.environ.get("OTEL_SEMCONV_STABILITY_OPT_IN", "")
        self._use_v137 = "gen_ai_latest_experimental" in env_var.split(",")
    
    def get_system_attribute(self) -> str:
        """Get the system/provider attribute name."""
        return "gen_ai.provider.name" if self._use_v137 else "gen_ai.system"
    
    def get_event_name(self, message_role: str, has_tool_result: bool = False) -> str:
        """Get the appropriate event name based on message type."""
        if self._use_v137:
            return "event.gen_ai.client.inference.operation.details"
        
        # v1.36.0 logic
        if has_tool_result:
            return "gen_ai.tool.message"
        return f"gen_ai.{message_role}.message"
    
    def get_choice_event_name(self) -> str:
        """Get the choice event name."""
        return "event.gen_ai.client.inference.operation.details" if self._use_v137 else "gen_ai.choice"
