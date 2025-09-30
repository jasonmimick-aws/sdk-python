"""OpenTelemetry GenAI semantic conventions version manager."""

import os
from typing import Dict, Optional, Any


class GenAIConventions:
    """Manages OpenTelemetry GenAI semantic conventions versioning."""
    
    def __init__(self):
        """Initialize with environment variable detection."""
        env_var = os.environ.get("OTEL_SEMCONV_STABILITY_OPT_IN", "")
        self._use_v137 = "gen_ai_latest_experimental" in env_var.split(",")
    
    def get_system_attribute(self) -> str:
        """Get the system/provider attribute name."""
        return "gen_ai.provider.name" if self._use_v137 else "gen_ai.system"
    
    def should_use_structured_attributes(self) -> bool:
        """Check if structured attributes should be used instead of events."""
        return self._use_v137
    
    def get_input_messages_attribute(self) -> str:
        """Get the input messages attribute name for v1.37.0."""
        return "gen_ai.input.messages"
    
    def get_output_messages_attribute(self) -> str:
        """Get the output messages attribute name for v1.37.0."""
        return "gen_ai.output.messages"
    
    def get_system_instructions_attribute(self) -> str:
        """Get the system instructions attribute name for v1.37.0."""
        return "gen_ai.system_instructions"
    
    def get_operation_details_event(self) -> str:
        """Get the operation details event name for v1.37.0."""
        return "gen_ai.client.inference.operation.details"
    
    def get_event_name(self, message_role: str, has_tool_result: bool = False) -> Optional[str]:
        """Get the appropriate event name based on message type.
        
        Returns None for v1.37.0 as events are replaced by structured attributes.
        """
        if self._use_v137:
            # v1.37.0: Events are replaced by structured attributes
            return None
        
        # v1.36.0 logic
        if has_tool_result:
            return "gen_ai.tool.message"
        return f"gen_ai.{message_role}.message"
    
    def get_choice_event_name(self) -> Optional[str]:
        """Get the choice event name.
        
        Returns None for v1.37.0 as choice events are replaced by output.messages attribute.
        """
        return None if self._use_v137 else "gen_ai.choice"
