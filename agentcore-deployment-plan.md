# AgentCore 2 Deployment Testing Plan

## Objective
Deploy two versions of Strands to AgentCore 2 to compare CloudWatch traces showing v1.36.0 vs v1.37.0 conventions.

## Deployment Strategy

### Version 1: Default (v1.36.0)
- Deploy from fork: `https://github.com/jasonmimick-aws/sdk-python`
- Branch: `feature/otel-genai-v137-support`
- Environment: No `OTEL_SEMCONV_STABILITY_OPT_IN` set
- Expected traces: `gen_ai.system`, `gen_ai.user.message`, etc.

### Version 2: Opt-in (v1.37.0)
- Same deployment source
- Environment: `OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental`
- Expected traces: `gen_ai.provider.name`, `event.gen_ai.client.inference.operation.details`

## CloudWatch Validation Points

### 1. Span Attributes
- **v1.36.0**: Look for `gen_ai.system = "strands-agents"`
- **v1.37.0**: Look for `gen_ai.provider.name = "strands-agents"`

### 2. Event Names
- **v1.36.0**: Multiple event types
  - `gen_ai.user.message`
  - `gen_ai.assistant.message`
  - `gen_ai.tool.message`
  - `gen_ai.choice`
- **v1.37.0**: Single consolidated event
  - `event.gen_ai.client.inference.operation.details`

### 3. Trace Structure
- Same span hierarchy
- Same timing and relationships
- Only naming conventions differ

## Deployment Steps

1. **Prepare Environment Variables**
   ```bash
   # v1.36.0 deployment
   # No additional env vars needed
   
   # v1.37.0 deployment  
   export OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental
   ```

2. **Deploy Both Versions**
   - Use same codebase from fork
   - Different environment configurations
   - Same test scenarios

3. **Generate Test Traffic**
   - Run identical AI agent scenarios
   - Include tool usage
   - Generate multiple conversation turns

4. **Compare CloudWatch Traces**
   - Filter by service name
   - Compare attribute names
   - Compare event structures
   - Validate backward compatibility

## Success Criteria

✅ **v1.36.0 traces show old conventions**
✅ **v1.37.0 traces show new conventions**  
✅ **Same functionality, different telemetry**
✅ **No breaking changes in behavior**

## Next Steps

Ready to proceed with AgentCore 2 deployment once Jaeger validation is complete.
