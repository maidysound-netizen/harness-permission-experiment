feat(todo): add done command and reject empty titles

Allow marking a todo as done by its list index via `done <index>`.
Raise ValueError on blank titles so empty todos are not saved.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
