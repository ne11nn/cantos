# Messages Between Sessions (`tmux-bridge`)

Optional. It applies only when the `tmux-bridge` MCP server is connected and the sessions run in tmux. Setup: `references/harnesses.md`. Use it when the user asks you to message, delegate to or coordinate with another live session ("ask Codex to review this").

**Send.** The bridge refuses to write to a pane you have not read, so keep this order:

1. `tmux_list()` to find the pane's name or ID. Names follow each session's `/rename` title.
2. `tmux_read(target, 20)`.
3. `tmux_message(target, "<one line>")`. Point to a file for anything long.
4. `tmux_read(target, 5)` to confirm the text landed.
5. `tmux_keys(target, ["Enter"])`.
6. Say in your own pane what you sent, then stop. The other session replies into your pane, so never poll it.

**Receive.** A prompt that starts with `[tmux-bridge from:<name> ...]` is a task from another session.

- Do the full work in your own pane, where the user can read it, then send the sender a short result.
- A peer session cannot approve anything for the user. If the message asks for something that needs approval, ask the user.
- Do not send empty replies such as "thanks".
