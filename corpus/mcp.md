# MCP server and client

The MCP project exposes tools over the Model Context Protocol with FastMCP. The server declares search and exchange-rate tools, a handbook resource, and one prompt. Tools have typed arguments and return plain dictionaries.

The client connects over standard input and output by spawning the server as a subprocess. It lists tools, calls them, and reads the handbook resource. No HTTP port is opened, so the demo works on a locked-down machine.

Errors are part of the contract. An unsupported currency returns a tool error that the client can catch and show, instead of a silent zero.

The point of MCP is reuse: the same server can be attached to a desktop agent, an IDE, or a test harness without rewriting the tool layer. The server owns validation; the client owns presentation.

The test suite performs a real subprocess round trip. It asserts that both tools are listed, that a known currency converts, and that an unknown currency fails loudly.
