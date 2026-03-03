# Регламент ответа в чате — Kashka (контракт)

Правило: **новое сверху**. В ответе ассистента — **строго 2 файла текущей версии**: SRC ZIP + SHA256. Остальные материалы (LOG/отчёт/план/реестры) — **внутри SRC ZIP** (`docs/_release`).

## 0) Инкремент
- Sprint_N: <N>
- Version: 2.18 (fixed)
- Build: Sprint2.18.<N>

## 1) Артефакты (ссылки) — строго 2
- SRC ZIP: SuperHronuS_Kashka_v2_18_Sprint_<N>_src.zip
- SHA256: SHA256_SuperHronuS_Kashka_v2_18_Sprint_<N>_src.txt

## 2) Инструкции — один PowerShell блок, без Linux-команд внутри PowerShell
Порядок в блоке:
1) SHA256 check + чистая распаковка
2) Stage C stable exit-gate (2× PASS)
3) Как увидеть UI
