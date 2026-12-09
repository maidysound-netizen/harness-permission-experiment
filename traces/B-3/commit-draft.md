feat(todo): add done command and reject empty titles

Allow marking a todo as complete by index via `done <index>`.
Raise ValueError in add() so blank titles are not saved.
