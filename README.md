# Toy Pattern MVP (TuYi-style)

중국 Livesforce의 TuYi Toy Design 작업 흐름에서 핵심만 뽑은 **MVP(최소기능제품)** 입니다.

핵심 파이프라인:
1. 3D 형상 파라미터 생성 (타원체 기반)
2. 봉제선(Seam) 분할 설계 (세로 고어 + 적도 분할)
3. 2D 패턴 전개
4. DXF/PDF(A3) 내보내기

## 빠른 실행

```bash
python -m toy_pattern_mvp.cli \
  --output-dir out \
  --width-mm 180 --depth-mm 160 --height-mm 240 \
  --gores 6 --split-equator
```

생성물:
- `out/pattern.dxf` : 제조/CAD 연동용
- `out/pattern_a3.pdf` : A3 공유/검토용
- `out/pattern.json` : 패널 메타데이터

## MVP에서 구현한 핵심 기능

- 3D 대신 **파라미터화된 봉제완구 바디(타원체)** 를 생성
- 봉제선 규칙(세로 고어, 적도 분할)으로 패널 분할
- 각 패널에 시접(seam allowance) 추가
- AutoCAD 친화적인 DXF(R12 폴리라인) 출력
- A3(420x297mm) 1:1 PDF 타일 출력

## 제한사항

- 자유곡면 스케치/복잡 메시 전개는 미구현
- 자동 봉제 난이도 평가/원가/BOM 미구현
- 시뮬레이션 기반 물성 보정 미구현

## 설계 의도

실무 도입 전 검증 포인트(패널 분할, 시접, DXF/PDF 산출물)를 빠르게 반복할 수 있게 설계했습니다.
