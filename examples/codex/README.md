# Retrieve a project decision in Codex

Already used the website commands? Run `codex mcp get intent-memory` to check the registered command. [Verify your existing store and save a confirmed decision](../claude-code/README.md#already-connected-or-using-the-website-commands) without repeating registration. The remaining instructions are for a separate disposable test.

For a read-only trial run `pipx run --spec intent-memory intent demo`. It uses bundled data and does not register a server. For a disposable test use a separate Codex profile without an existing `intent-memory` entry. Registration affects that profile beyond this chat.

1. Open the [shared fixture and Bash walkthrough](../claude-code/README.md#prepare-a-synthetic-decision). Pick source or installed package. Run its first block **up to and including the CLI check**. Skip the Claude registration line. Keep the same shell and the printed absolute store path. On Windows use the virtual environment’s `Scripts/intent-mcp.exe` for the package.
2. Register exactly one server with the corresponding command below. Check `codex mcp get intent-memory` for the executable and absolute root. If you already registered the quick setup on the website, use a separate test profile or verify that configuration instead of registering twice.

   **Source**

   ```bash
   codex mcp add intent-memory -- python -X utf8 "$INTENT_HOME/source/scripts/mcp_server.py" --root "$INTENT_HOME"
   ```

   **Installed package**

   ```bash
   codex mcp add intent-memory --env PYTHONUTF8=1 -- "$INTENT_HOME/venv/bin/intent-mcp" --root "$INTENT_HOME"
   ```

3. In a new Codex session request `memory_check`. Compare the store fingerprint with CLI `check` if available. For older builds compare the configured paths and later verify the unique decision ID. A listing alone only confirms registration. Stop here for read-only use.
4. For the synthetic write test, review `one.json` and the storage details in the walkthrough. Authorization enables writes across the entire store. Use your route’s write block only with consent. It finishes by turning off writes with `authorize --off`, preserving history. If interrupted, run that command with the same CLI and root. Check revision 3 and one decision.
5. Run the [fresh-session checks](../claude-code/README.md#test-fresh-sessions) in Codex. Compare the actual tool calls, event ID, exception and unrelated project result. Remove only your test registration with `codex mcp remove intent-memory` before discarding the temporary store.

For your own work, choose a private permanent directory outside version control. Set the CLI and server to that same absolute root and register your project ID. Use confirmed decisions and genuine authorization wording. Check the current revision before each change. Never reuse the fixture’s consent or revision numbers in an existing store.
