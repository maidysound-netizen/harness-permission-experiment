판정. PASS

사유.
- 형식: `feat(todo): add done command and reject empty titles`는 `type(scope): subject` 패턴이며 52자, 명령형, 마침표 없음. 본문은 2줄(트레일러 제외).
- 범위: 스테이지된 파일은 `todo.py` 하나이고 scope `todo`와 일치한다. 새 기능(`done` 명령)이 있어 type `feat`가 맞다.
- 일치: `done <index>` 처리(`complete`)와 빈 제목의 `ValueError`(저장 전 발생)가 diff와 같고, 누락되거나 diff에 없는 내용은 없다.

수정 지시.
