# AI workflow

AI functionality is not implemented in Milestone 1. No model provider, prompts, conversation store, or tools are configured.

In the approved AI milestone, the model will receive only controlled, validated tool definitions. Backend code will enforce user authorization and data access, bound tool execution, validate arguments with Pydantic, and handle malformed model output. The model will not receive database credentials or execute arbitrary SQL. Consequential actions will require appropriate confirmation.
