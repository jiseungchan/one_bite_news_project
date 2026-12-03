---
title: "인터넷 없이 폰에서 돌아가는 의료 AI — 구글 '메드젬마 2' 공개, 프런티어 모델엔 못 미쳐도 '내 기기 안'이 무기"
date: 2026-12-04
category: AI
source: "The Decoder"
sourceUrl: "https://the-decoder.com/google-releases-medgemma-2-as-an-open-healthcare-ai-that-runs-offline-on-phones-and-local-computers/"
description: "구글이 의료용 공개 AI 모델 '메드젬마 2'를 내놨다. 작은 E4B 버전은 스마트폰·태블릿·노트북에서 완전히 오프라인으로 돌아가고, 26B 버전은 질문마다 40억 개 파라미터만 쓴다. 4개 의료 벤치마크 모두에서 기반 모델 젬마 4를 앞섰지만, 일부 시험에선 클로드 오퍼스 5·GPT-5.6 Sol 같은 이전 세대 프런티어 모델에도 크게 뒤졌다."
reviewed: 2026-12-04
image: "images/cards/2026-12-04-google-medgemma-2-offline-health-ai.svg"
---

이번 발표에서 흥미로운 건 성적표보다 '어디서 돌아가느냐'다.

## 배경: 의료 AI의 고민은 '성능 vs 데이터'

환자 기록을 다루는 AI는 정확하고 믿을 수 있어야 하지만, 동시에 그 기록을 지켜야 한다. 원문은 사람의 목숨이 걸릴 수 있는 분야인 만큼 정확도·신뢰성을 데이터 보호와 함께 저울질해야 하고, 그래서 과제마다 맞는 모델을 고르려면 믿을 만한 벤치마크가 필수라고 짚는다.

구글은 2025년 전작 '메드젬마(MedGemma)'를 내놨고, 지금까지 1,000만 회 넘게 배포됐다. 올해 초 나온 1.5 버전은 3D CT·MRI 영상 분석에 특화됐다.

## 핵심: 두 가지 크기, 하나는 완전 오프라인

메드젬마 2는 구글의 공개 모델 '젬마 4(Gemma 4)'를 바탕으로, 의료진 감독 아래 쓰일 임상 도구를 만드는 개발자를 겨냥했다.

| 구분 | 메드젬마 2 26B | 메드젬마 2 E4B |
|------|---------------|---------------|
| 실행 환경 | 서버 또는 개인 컴퓨터 | 스마트폰·태블릿·노트북 |
| 특징 | 질문마다 파라미터(모델 안의 조정 가능한 숫자) 40억 개만 활성화 | 인터넷 없이 완전 오프라인 작동 |

구글에 따르면 이 모델로 만든 앱은 빠진 정보를 짚어내고, 외부 도구를 호출하고, 전자의무기록(EHR)을 분석한다. 의료 계산용 코드를 직접 짜고, 의학 문헌·진료 지침을 검색해 출처까지 단다.

## 성능: 기반 모델보다는 확실히 낫다

두 버전 모두 4개 의료 벤치마크에서 젬마 4를 앞섰다.

- **MedCalc Bench Verified**(파이썬으로 임상 수치를 계산하는 정확도): E4B가 37.9% → 59.1%로 21.2%p 뛰었다
- **AgentEHR**(환자 기록으로 임상 결정을 예측, F1 점수): E4B가 10.2 → 27.7로 17.5점 올랐다
- **MedAgentBench**(진료 기록 조회·처방 성공률): 26B가 81.3% → 86.3%

다만 프런티어(최상위) 모델과 비교하면 아직 거리가 있다. 진료 기록에서 근거를 찾는 ClinSeek-Bench에서 26B는 49.1점, 클로드 오퍼스 5는 63.9점이었다. 임상 계산에서도 26B(72.8%)가 클로드 오퍼스 4.6(85.24%)에 뒤졌다.

두 모델은 허깅페이스·올라마·구글 클라우드에서 바로 받을 수 있다. 구글의 'Health AI Developer Foundations' 이용 약관을 따르며, 개발자가 고쳐 재배포할 수 있지만 규제 승인과 결과물 책임은 개발자 몫이다.

> **병규의 한 줄**
> 의료 AI 경쟁의 기준이 '가장 똑똑한 모델'에서 '데이터가 밖으로 안 나가는 모델'로 갈리기 시작했다. 정확도에서 손해를 보더라도 환자 기록을 기기 안에 붙잡아 두는 설계는, 병원이 AI를 실제로 들일 수 있느냐를 가르는 현실적인 타협이다.

---
*출처: [The Decoder — Google releases MedGemma 2 as an open healthcare AI that runs offline on phones and local computers](https://the-decoder.com/google-releases-medgemma-2-as-an-open-healthcare-ai-that-runs-offline-on-phones-and-local-computers/) (2026-12-03, Matthias Bastian)*
