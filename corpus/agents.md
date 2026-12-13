# LangGraph agent design

The LangGraph project builds a small state machine with three moving parts: an assistant node, a tool node, and a conditional edge between them. The assistant node calls a chat model. If the model returns tool calls, the graph routes to the tool node and then back to the assistant.

Conversation state is a list of messages annotated with an additive reducer. A checkpointer stores that state per thread, so a second turn can continue the same conversation without resending history by hand.

Tools are ordinary functions with typed arguments and docstrings. The calculator parses arithmetic with the AST module and refuses anything outside basic operators. Unit conversion is table-driven.

The graph accepts any chat model. Tests inject a scripted model that returns predetermined tool calls, which exercises the real routing and tool execution without a network request. Production injects a hosted model and leaves the graph unchanged.
