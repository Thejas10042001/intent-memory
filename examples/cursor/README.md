# Wire intent-memory into Cursor

Already used the website commands? Check the server and its five tools in Cursor’s MCP settings. [Verify your existing store and save a confirmed decision](../claude-code/README.md#already-connected-or-using-the-website-commands) without repeating registration. The remaining instructions are for a separate disposable test.

Follow the [source or installed-package walkthrough](../claude-code/README.md) for a disposable store. Choose one route and replace only its Claude Code registration and connection steps with the following. Skip all write steps for a read-only trial.

1. Merge the `intent-memory` entry from [mcp.json](mcp.json) into the project's `.cursor/mcp.json`. For source, replace the script path and the absolute store root printed by the walkthrough. For the package, use the absolute path to the environment's `intent-mcp` executable as `command` and keep only `["--root", "/absolute/path/to/private-store"]` in `args`, replacing the path. For older Windows packages set `"env": {"PYTHONUTF8": "1"}` on that server.
2. In Cursor's MCP settings check that the server is connected and exposes five tools. Ask for `memory_check` and compare it with your route's CLI check. If disconnected, correct the executable and store paths and restart the client before continuing.
3. For the write trial, return to your route's authorization and write block. It disables writes again before querying. With authorization, both `memory_learn` and `memory_withdraw` can change this store.
4. Run the [fresh-session checks](../claude-code/README.md#test-fresh-sessions) before adding a project rule. Then copy [the project rule](rules/intent-memory.mdc) into `.cursor/rules/` and specify your registered project ID there. The rule asks the model to use read tools only. It cannot enforce write permissions. Repeat the checks with the rule enabled. Record the tool calls separately. The second run tests instruction following.

Remove the test entry and rule before deleting the temporary store. Keep unrelated settings intact.
