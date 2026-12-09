# 글자국 — 작업 메모 (Claude용)

- **시작할 때 `git pull`로 GitHub 최신본부터, 끝나면 바로 커밋·푸시**(2026-12-09). 여러 채팅이 같은 작업 공간·원본을 고친다 — 시작할 때 `git status`에 남의 커밋 안 된 수정이 있으면 지우지 말고, 잠시 지켜보고(파일 시간) 사용자에게 알린 뒤 이어받는다. 버전 번호가 겹치면 내 것을 다음 번호로.
- 사람용 안내는 claude.ai 프로젝트 문서 '글자국-전체-안내'(정해진 것·파일 위치·다음에 챙길 것)와 '글자국-작업-규칙'. 기획·디자인에서 새로 정한 게 생기면 '글자국-전체-안내'도 고친다.
- 앱 본체는 `src/geuljaguk.html` 한 파일. 기능 수정은 이 파일에서 하고, 버전 주석은 `v11.NNN:` 형식으로 남긴다 (현재 v11.215).
- **APK·HTML 파일은 사용자가 요청할 때만 만들어 보낸다**(2026-11-28 사용자 지시). 평소 수정은 원본 고치기 → 점검 → git 커밋까지만. **미리보기는 사용자가 직접 말할 때만 업데이트**(2026-12-08 사용자 지시). versionCode는 APK를 만들 때만 올린다.
- APK를 만들 때는 사용자용·운영자용 두 가지를 **항상 같이** 만든다. 차이는 `const ADMIN_BUILD = true/false;` 한 줄뿐이며 `tools/prepare_www.py --admin` 이 바꿔 준다. 원본 HTML은 `false`(사용자용)로 둔다.
- 배경음악 기능은 v11.123에서 제거했다(음악 탭·설정 줄·이용 팁·음악 파일 삭제, `bgmOn`은 항상 false). 되살리려면 v11.122의 git 기록에서 `bgmdata-*` 블록을 가져온다.
- 빌드: `npm ci`(postinstall로 patch-package가 카카오 플러그인의 옛 jcenter 저장소를 고침) → `bash tools/build.sh` → `out/글자국-사용자용.apk`, `out/글자국-운영자용.apk`. Android SDK·JDK 21 필요. Claude 작업 공간에서는 gradlew 다운로드가 막혀 `GRADLE=gradle bash tools/build.sh`, Maven Central 429가 나면 몇 번 다시 시도.
- 점검: `python3 tools/smoke_test.py` (브라우저 미리보기로 주요 화면 열어 보기). **전체 점검은 `bash tools/qa/run_all.sh`** — 기본 점검 + 전체 기능(사용자용·운영자용) + 기능별 점검(`tools/qa/check_*.py` 등)을 한 번에, 끝에 '모두 통과'. 새 기능을 넣으면 `tools/qa/check_<기능>.py`를 하나 추가해 둘 것(2026-12-04부터 저장소 보관).
- 안드로이드 고유 코드: `android/app/src/main/java/com/geuljaguk/app/` (MainActivity: 카카오 초기화·위젯 새로고침, widget/: 위젯 6종 — v11.198 StepWidget 한 걸음 도장·SkyWidget 하늘).
- 위젯 데이터: `android/app/src/main/res/raw/widget_data.json` (시간대별 한 줄 + 글귀·한 걸음 guide·위젯용 한 문장 step). 명언을 바꾸면 이 파일도 같이 갱신해야 한다.
- 대상 SDK: compileSdk·targetSdk 36(Android 16), minSdk 24(Play 자동 보호 요건, v11.170 AAB부터) — 2026-08-31부터 플레이 제출 필수. 작업 공간엔 platforms;android-36을 sdkmanager로 설치함. 화면 꽉 차기는 capacitor.config의 adjustMarginsForEdgeToEdge "auto"가 처리.
- 정확한 알람 권한(SCHEDULE_EXACT_ALARM / USE_EXACT_ALARM)은 매니페스트에서 제거 유지 (플레이 정책).
- 서버 쪽(보안 규칙·함수·웹)을 바꾸면 사용자에게 **Firebase 재배포가 필요하다고 꼭 알린다**.
- `firebase/public/`은 공유 링크 웹페이지 결과물(웹 앱, 글귀별 q/번호, og 그림, assetlinks). 명언이 바뀌면 `python3 tools/build_web.py`로 다시 만든 뒤 Firebase 배포(v11.195부터 그림까지 30초쯤). 명언 문장은 그대로이고 화면·안내 글만 바뀌면 `python3 tools/build_web.py --app-only`(웹 앱만). (2026-11-12 복원본 스크립트 — 그림 모양이 예전과 거의 같지만 완전히 같진 않음)
- 2026-11-12 작업 공간 초기화 후 test48 APK와 v11.119 HTML에서 복원함. 위젯 자바 코드는 APK에서 되살려 다시 정리한 것.
- 사용자는 한국어로 소통, 5060 대상 앱. 맞춤법·띄어쓰기는 표준어 기준.
- Firebase 코드 묶음 `assets/firebase-bundle.js`는 `node tools/firebase-bundle/build.mjs`로 다시 만든다(firebase 11.10.0 + app-check 포함).
- App Check(Play Integrity)는 앱에 들어가 있지만 Firebase 콘솔에서 '적용'은 꺼 둔다. 켜면 스토어 설치본이 아닌 APK(테스트용·GitHub 빌드)는 서버 접속이 막힌다.
- `firebase/deploy-windows.bat`는 반드시 CRLF 줄바꿈 유지(.gitattributes). 파이썬 등으로 고칠 때 LF로 바뀌면 윈도우에서 명령이 깨진다. zip을 보내기 전 `file`로 'CRLF line terminators' 확인.

## 반복 작업은 스크립트로 (2026-12-04) — 순서를 손으로 다시 짜지 말 것
- 출시용 AAB: `GJ_KEYSTORE_PASSWORD='(사용자에게 받기)' bash tools/release/aab.sh` → 점검·versionCode+1·빌드·서명 확인·커밋까지. 결과 `out/글자국-v1.0-<번호>-출시용.aab`. 출시 노트는 CHANGELOG에서 지난 AAB 이후 내용으로 `<ko-KR>` 형식.
- 테스트 APK 둘: `bash tools/release/test_apk.sh` → `out/글자국-v1.0-test<번호>-{사용자용,운영자용}.apk`.
- 미리보기: `bash tools/release/preview.sh` → 그다음 get_artifact로 version 확인 후 publish_files(slug f896c03a-0822-46bb-96c1-3c6a0d7bdd91, mode patch, as index.html, path out/preview/index.html).
- Firebase zip: `bash tools/release/firebase_zip.sh` (명언이 바뀌었으면 `--full`).
- 점검을 건너뛰어야 할 때만 `SKIP_QA=1`.

## 작업 방식 (2026-11-28 사용자 지시 — 속도)
- APK·HTML·Firebase zip은 **요청할 때만** 만든다. 서버·웹이 바뀌면 "재배포 필요"만 알리고, zip은 재배포 직전 요청 시 한 번.
- 점검: 문구·색만 바꾼 경우 `python3 tools/smoke_test.py`만. 기능·화면 구조를 바꾼 경우에만 전체 기능 점검(Playwright 시나리오).
- 미리보기 댓글이 연달아 오면 모아서 한 번에 고치고, 버전도 한 번만 올린다.
- 버전별 상세 기록은 `docs/CHANGELOG.md`에 남긴다(이 파일엔 원칙만).
- 지금 꼭 지킬 문구 원칙: 설정이 바뀌는 안내는 '…되었습니다/했습니다', 그 밖은 원래 말투. 게시판 이름은 '명언 제작소'(코드 이름 board·posts).
- `out/`에는 최근 APK만 남긴다(예전 test APK는 지움).

- Play 앱 서명 키(2026-11-30 Play Console 표시 3개) SHA-1: B6:14:56:AD:…:02:06 / EE:8F:8E:02:…:B0:05 / DD:5A:C0:BF:…:52:3F — 카카오 키 해시 thRWrYzwihEKBnfL52WBhq5wAgY= · 7o+OAkjefDiov3bWaIqu0v7SsAU= · 3VrAv0e9aVoELKNYP3/nEphMUj8=. SHA-256은 tools/build_web.py SHA256 목록(assetlinks)에 있음.
- 테스트 APK 서명 키는 `android/test-key/debug.keystore`로 고정(출시용 업로드 키 아님). 지문 SHA-1 D2:D1:FB:05:33:F7:8B:55:CF:A6:80:D7:E3:3A:62:AB:2C:48:23:E9 / 카카오 키 해시 0tH7BTP3i1XPpoDX4zpiqyxII+k= — Firebase·카카오 콘솔에 등록해야 테스트 APK에서 구글·카카오 로그인이 됨.

## 다음 앱 업데이트 때 사용자에게 먼저 꺼낼 것 (2026-11-29 사용자 요청)
- **차단 기능은 v11.175에서 다시 넣음**(원본에 있음, 아직 AAB 미반영). 그 AAB가 Play에 게시되면 Play Console 콘텐츠 등급 설문의 '사용자·콘텐츠 차단 기능'을 '아니요'→'예'로 바꾸라고 꼭 안내.
- **코드 최적화(R8) 켜기**: Play Console '다음 출시 버전을 위한 발견 항목'에서 DEX 난독화 비율 4%(기준 25%), 해결 기한 2027년 2월. `android/app/build.gradle` release의 `minifyEnabled false` → `true`(+`shrinkResources true`), `proguard-rules.pro`에 Capacitor·카카오·위젯·Firebase 보존 규칙 추가 후 AAB로 로그인·위젯·공유 전부 점검.
- v11.173·v11.174는 AAB 84로 나감. v11.175(차단 기능, 오류 기록)·v11.176~193(프로필 만들기 새 디자인, 아이콘 모아 보기 등)은 원본에만 있음 → 다음 AAB(85)에 함께 나감.
- **v11.191부터 명언 제작소 공감에 dayKey·dayLikedBy를 함께 씀 → 이 버전이 담긴 AAB를 올리기 전에 반드시 Firebase(보안 규칙) 재배포가 먼저**(안 하면 공감이 거절됨).
- 오류 기록: 빈 `catch`는 쓰지 말고 `catch (e) { logErr('어디', e); }`. 기기에만 최근 30개 저장(`errLog`), 문의사항 화면에서 사용자가 복사·이메일로 보냄. 서버로 보내지 않음(보내게 바꾸면 개인정보처리방침·Play 데이터 보안 '진단' 항목 수정 필요).
- 업로드 키는 `/home/claude/release/geuljaguk-upload-2026.jks`(alias upload, 비밀번호는 사용자에게 물어볼 것 — 파일에 적지 않음). 출시용 AAB: `GJ_KEYSTORE_*` 환경변수 + `GRADLE=gradle bash tools/build.sh release`, 다음 versionCode 91(Play에 80·81·82·84 사용함, 83은 테스트 APK test84에 씀).
