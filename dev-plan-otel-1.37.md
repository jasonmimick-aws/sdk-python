# Development Plan: OpenTelemetry GenAI Semantic Conventions v1.37.0 Support

## Issue Reference
- GitHub Issue: https://github.com/strands-agents/sdk-python/issues/877
- OpenTelemetry GenAI Spec: https://opentelemetry.io/docs/specs/semconv/gen-ai/

## Problem Statement
Strands currently uses OpenTelemetry GenAI Semantic Conventions v1.36.0. Version v1.37.0 introduced breaking changes that require opt-in support via environment variable.

## Key Findings

### Breaking Changes (v1.36.0 → v1.37.0)
- **Attribute Rename**: `gen_ai.system` → `gen_ai.provider.name`
- **Event Names Completely Changed**: 
  - OLD: `gen_ai.system.message`, `gen_ai.user.message`, `gen_ai.assistant.message`, `gen_ai.tool.message`, `gen_ai.choice`
  - NEW: `event.gen_ai.client.inference.operation.details` (single consolidated event)
- **New Attributes Added**: 
  - `gen_ai.input.messages` (opt-in)
  - `gen_ai.output.messages` (opt-in) 
  - `gen_ai.system_instructions` (opt-in)
- **Event Structure**: Complete overhaul from multiple specific events to single consolidated event

### Current Strands Usage (BREAKING CHANGES IDENTIFIED)

#### Attributes using `gen_ai.system` (→ `gen_ai.provider.name`)
Located in `src/strands/telemetry/tracer.py`:
- Line 253: `"gen_ai.system": "strands-agents"` (model invoke span)
- Line 315: `"gen_ai.system": "strands-agents"` (tool execution span)  
- Line 458: `"gen_ai.system": "strands-agents"` (agent invoke span)
- Line 534: `"gen_ai.system": "strands-agents"` (swarm invoke span)

#### Event Names (MAJOR BREAKING CHANGES)
Located in `src/strands/telemetry/tracer.py`:
- Line 230: `return "gen_ai.tool.message"` → `event.gen_ai.client.inference.operation.details`
- Line 232: `return f"gen_ai.{message['role']}.message"` → `event.gen_ai.client.inference.operation.details`
- Line 296: `"gen_ai.choice"` → `event.gen_ai.client.inference.operation.details`
- Line 328: `"gen_ai.tool.message"` → `event.gen_ai.client.inference.operation.details`
- Line 361: `"gen_ai.choice"` → `event.gen_ai.client.inference.operation.details`
- Line 432: `"gen_ai.choice"` → `event.gen_ai.client.inference.operation.details`
- Line 507: `"gen_ai.choice"` → `event.gen_ai.client.inference.operation.details`
- Line 543: `"gen_ai.user.message"` → `event.gen_ai.client.inference.operation.details`
- Line 558: `"gen_ai.choice"` → `event.gen_ai.client.inference.operation.details`

### Official OpenTelemetry Guidance
Existing instrumentations using v1.36.0 or prior:
1. **SHOULD NOT** change default behavior (keep v1.36.0)
2. **SHOULD** introduce `OTEL_SEMCONV_STABILITY_OPT_IN` environment variable
3. **SHOULD** support `gen_ai_latest_experimental` value for v1.37.0 opt-in
4. Default behavior must remain v1.36.0 for backward compatibility

## Required Implementation

### 1. Environment Variable Support
- Check `OTEL_SEMCONV_STABILITY_OPT_IN` environment variable
- Parse comma-separated values
- Look for `gen_ai_latest_experimental` flag

### 2. Attribute Mapping Logic
- **v1.36.0 (default)**: Continue using `gen_ai.system`
- **v1.37.0 (opt-in)**: Use `gen_ai.provider.name` instead

### 3. Event Name Mapping Logic (MAJOR CHANGE)
- **v1.36.0 (default)**: Continue using existing event names:
  - `gen_ai.system.message`, `gen_ai.user.message`, `gen_ai.assistant.message`
  - `gen_ai.tool.message`, `gen_ai.choice`
- **v1.37.0 (opt-in)**: Use new consolidated event name:
  - `event.gen_ai.client.inference.operation.details`

### 4. Implementation Strategy
- Create a convention version detector/manager class
- Centralize attribute and event name mapping logic
- Modify all telemetry calls to use the mapping logic
- Ensure backward compatibility is maintained

### 5. Implementation Location
- Primary changes in `src/strands/telemetry/tracer.py`
- Possible config changes in `src/strands/telemetry/config.py`
- New utility class for convention version management

### 4. Backward Compatibility
- Default behavior unchanged (v1.36.0)
- Only opt-in users get v1.37.0 behavior
- No breaking changes for existing users

## Implementation Strategy - FAST TRACK

### ✅ **Existing Test Infrastructure Analysis**
- **40 comprehensive test functions** covering all telemetry scenarios
- Perfect mock infrastructure (`mock_tracer`, `mock_span`, `clean_env`)
- All attribute and event assertions already tested
- Environment variable testing fixtures available

### **Minimal Implementation Plan**
1. **Create Convention Manager** (5 min)
   - Simple class to detect `OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental`
   - Return appropriate attribute/event names based on version

2. **Update Tracer Class** (10 min)
   - Add convention manager to tracer
   - Replace hardcoded strings with manager calls

3. **Add v1.37.0 Tests** (10 min)
   - Duplicate 5-10 key existing tests
   - Update assertions for v1.37.0 expected values

4. **Validate** (5 min)
   - Run existing 40 tests (ensure v1.36.0 works)
   - Run new tests (ensure v1.37.0 works)

**Total Implementation Time: ~30 minutes**

## Files to Modify
- `src/strands/telemetry/tracer.py` (primary changes)
- `src/strands/telemetry/config.py` (possible env var handling)
- Tests for both convention versions

## Status - MAJOR UPDATE REQUIRED ⚠️
- [x] Initial research completed
- [x] Deep dive investigation completed - **MAJOR BREAKING CHANGES IDENTIFIED**
- [x] **COMPLETED**: Basic implementation (INCORRECT - needs major fixes)
- [x] **COMPLETED**: Code pushed to fork 
- [x] **COMPLETED**: Jaeger validation setup
- [x] **VERIFIED**: Official spec confirms customer data is 100% accurate
- [ ] **IN PROGRESS**: Correct implementation based on official v1.37.0 spec
- [ ] **NEXT**: Updated AgentCore deployment testing

## Correct v1.37.0 Implementation Required 🔧

### Breaking Changes (Official Spec Confirmed):
1. **Events → Attributes Paradigm Shift**:
   - OLD: `gen_ai.user.message`, `gen_ai.assistant.message`, `gen_ai.tool.message`, `gen_ai.choice` events
   - NEW: `gen_ai.input.messages`, `gen_ai.output.messages`, `gen_ai.system_instructions` attributes

2. **New Event**: `gen_ai.client.inference.operation.details` (not `event.` prefix)

3. **Provider Rename**: `gen_ai.system` → `gen_ai.provider.name` ✅ (already implemented)

### Implementation Fixes Needed:
- ❌ Fix event name: Remove `event.` prefix
- ❌ Add structured attributes for input/output messages  
- ❌ Add system instructions attribute
- ❌ Implement opt-in structured content capture

## Complexity Assessment
**SIGNIFICANTLY MORE COMPLEX THAN INITIALLY THOUGHT**

The changes involve:
- 4 attribute renames (`gen_ai.system` → `gen_ai.provider.name`)
- 9+ event name changes (all consolidated to single event type)
- New event structure and data format
- Potential changes to event payload structure

This is not a simple attribute rename but a comprehensive overhaul of the GenAI telemetry conventions.
