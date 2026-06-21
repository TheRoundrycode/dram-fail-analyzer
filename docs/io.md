# io.md — I/O·핀·접점 이상 후보 탐지

> 담당 모듈: `src/io_analysis/`  ·  관련 Phase: 4 (확장 기능)
> 기본 분석과 **분리된 모듈**로 구현(optimization.md §4). 선택 컬럼([data.md](data.md) §2) 있을 때만 동작.

## 1. 목적 / 포지션
DRAM은 외부와 데이터를 주고받는 신호 경로(패키지·소켓·채널·핀/볼·DQ라인)를 가진다.
특정 경로에서 Fail이 집중되면 의심 가능. **"핀 고장 확정"이 아니라 이상 후보 탐지**로 설계.

## 2. 분석 질문 (구현 목표)
1. 특정 dq_line에서 Fail 집중?
2. 특정 pin_id에서 Fail 반복?
3. 특정 channel_id / socket_id에서만 Fail 증가?
4. Retest 후 Pass 전환 비율이 높은가?
5. 같은 DQ라인 문제가 다른 Tester에서도 재현?
6. 특정 bit_index/bank/row/col에서만 집중?

## 3. 판단 로직 (3가지 후보 분기) — 점수/규칙 테이블로 데이터화
### A) 접촉/장비 문제 가능성 ↑ 조건
특정 socket_id만 Fail↑, 특정 channel_id만 Fail↑, Retest 후 Pass 전환↑, fail_code 분산↑, 다른 Tester에선 약함.
→ "특정 소켓/채널 영향 가능성. 다른 Tester/Socket 교차 측정 필요."

### B) 특정 I/O 라인 문제 가능성 ↑ 조건
특정 dq_line Fail 집중, Retest 후에도 Fail 반복, 여러 Tester에서 동일 DQ라인 재현, 특정 bit_index 동반.
→ "특정 입출력 라인 Fail 반복. 장비 접촉 vs 제품 I/O 경로 구분 위해 교차 측정·재현성 확인 필요."

### C) 내부 메모리 Array 위치 문제 가능성 ↑ 조건
특정 bank_id 집중, 특정 row_addr/col_addr 집중, 특정 bit_index 반복, Tester/Socket 무관하게 재현.
→ "특정 Bank/주소 영역 Fail 반복. 접촉보다 내부 메모리 특성·조건 민감도 추가 검증 필요."

## 4. 가설 연결
결과는 [analysis.md](analysis.md) **H7(I/O·핀·접점 이상 후보)** 점수와 H3(장비/접촉)에 반영.
조건 충족 개수를 **가중 합산**하여 후보별 신뢰도 산출(임계값 `config/thresholds.yaml`).

## 5. 주의 문구 (고정)
"본 기능은 특정 핀/회로의 물리적 고장을 확정하지 않습니다. 테스트 데이터에서 특정 I/O 라인·접점·채널·소켓에
Fail이 집중되는지 확인해 **추가 검증 후보를 제안**하는 기능입니다."

## 6. 출력 (화면은 [ui.md](ui.md) §변수별 분석 > I/O·접점 탭)
DQ Line / Socket / Channel별 Fail Rate Bar Chart + 후보 분기별 해석 카드.
