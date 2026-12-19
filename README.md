# app-data

앱들이 읽어 가는 공개 자료. 비밀 값(키·토큰·개인정보)은 절대 두지 않는다.

## 한자콩 시험 일정
- 앱이 읽는 주소: `https://apphappytogether-hue.github.io/app-data/hanjakong/exam_schedule.json`
- 한국어문회 첫 화면(https://www.hanja.re.kr/)을 한 번 읽어 갱신. 어문회 사이트가 해외 서버 접속을 끊어서 GitHub Actions가 아니라 한국의 Mac에서 협업 폴더 스크립트 8_일정올리기.sh로 올림
- 못 읽으면 파일은 이전 그대로(앱도 마지막 파일을 씀)
- 다음 해 일정이 그림 공지로만 있을 때: `hanjakong/exam_schedule_manual.json`에 옮겨 적으면 합쳐짐(글자로 읽힌 회차가 우선)
- 스크립트 원본: 협업 폴더 `projects/android_project/reports/아이디어/한자콩/데이터/스크립트/6_시험일정.py` → 고치면 `scripts/hanjakong_schedule.py`로 복사
