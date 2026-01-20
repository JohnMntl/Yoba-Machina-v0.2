# What Has Been Done — 20 января 2025

---

## Сессия 3: v1.1 — Neon, Imgflip, Архитектура (вечер)

### 1. Подключена база данных Neon (PostgreSQL)

**Файл:** `backend/app/config.py`

- Добавлена функция `get_database_url()` с поддержкой SSL для Neon
- Настроен connection pooling (`pool_pre_ping`, `pool_recycle`)
- DATABASE_URL берётся из `.env` файла

```python
# Neon требует SSL
if "neon.tech" in url and "sslmode" not in url:
    url = f"{url}?sslmode=require"
```

### 2. Спарсено 100 мемов с Imgflip

**Файл:** `backend/app/services/imgflip_parser.py`

**Результат:**
- 100 шаблонов мемов
- 898 примеров использования (alt_text с текстами)
- Картинки скачаны в `data/imgflip_memes/images/`

**Файлы данных:**
```
data/imgflip_memes/
├── templates_with_examples.json  # 100 шаблонов + примеры
├── templates_basic.json          # Базовая информация
└── images/                       # 100 картинок (.jpg, .png)
```

### 3. Разобрана архитектура генерации мемов

**Файл:** `backend/app/services/meme_generator.py`

**3 режима генерации:**

| Режим | Описание |
|-------|----------|
| `template` | Шаблон + LLM генерирует текст |
| `ai_generated` | DALL-E/Imagen картинка + LLM текст |
| `hybrid` | LLM выбирает шаблон → генерирует текст |

**Провайдеры LLM:**
- OpenAI (GPT-4, DALL-E)
- Anthropic (Claude)
- Google (Gemini, Imagen)

### 4. Определён пайплайн обработки шаблонов

```
ЭТАП 1: Vision анализ (Claude)
────────────────────────────
Картинка → tags, ai_context, text_zones

ЭТАП 2: Крипто-контекст (позже)
────────────────────────────────
crypto_examples, sentiment, emotions, best_for
```

### 5. Выбран стек для фронтенда

**Решение:** Lovable (фронт) + Flask (бэкенд) + Neon (БД)

- Lovable генерирует React + Tailwind UI
- Экспорт в GitHub
- Подключение к Flask API вручную

---

## Сессия 2: База данных и контекст

### Обновления в базе данных (models)

**Файл:** `backend/app/models/template.py`

Модель `MemeTemplate` включает:
- `ai_context` (Text) — описание мема для AI
- `example_texts` (JSON) — примеры хороших текстов

Модель `TextZone` включает все поля для позиционирования и стилизации текста.

### Обновления в templates.json (v2.0)

Каждый шаблон теперь содержит:
- `ai_context` — текстовое описание для AI (как использовать мем)
- `crypto_examples` — примеры крипто-мемов
- `sentiment`, `emotions`, `humor_type`, `crypto_tags`, `best_for`

### Пример ai_context из templates.json:

```json
"ai_context": "Two-panel meme. Top panel: Drake looks away disapprovingly.
Bottom panel: Drake points approvingly. Use for showing a bad/common choice
vs a better/smarter choice. In crypto context: compare trading strategies,
TradFi vs DeFi, paper hands vs diamond hands."
```

---

## Сессия 1: Таксономия и шаблоны

### 1. Создана таксономия мемов для крипто-контента

**Файл:** `meme-categories-crypto.md`

**Структура категоризации (v2.0):**
- **Sentiment**: bullish, bearish, neutral
- **Emotions**: sarcasm, copium, fomo, panic, euphoria, depression
- **Humor Type**: comparison, reaction, revelation, progression, label, dialogue
- **Crypto Context**: personas, events, culture, tradfi

### 2. Детально проработана категория COPIUM

- Уровни копиума (8 уровней от "It's just a correction" до *тишины*)
- Копиум vs Hopium различия
- Копиум-фразы для генерации мемов
- Рекомендуемые мемы для копиума

### 3. Добавлены крипто-специфичные категории

| Категория | Описание |
|-----------|----------|
| Degen Culture | 100x leverage, ape in, yolo |
| Whale vs Retail | Манипуляции, exit liquidity |
| Rekt Culture | Ликвидации, rug pulls |
| Alpha & Calls | Инфлюенсеры, NFA, paid groups |
| Timing & Cycles | Halving, bull/bear cycles |
| CEX vs DEX | Not your keys, exchange collapse |
| CT Personas | Guru, Maxi, Moonboy, Doomer |
| Trading Specific | Entries, exits, PnL |
| Moonboy Culture | To the moon, unrealistic targets |
| HODL Culture | Diamond/Paper hands |
| Shitcoin Culture | Memecoins, 100x dreams |
| Narratives | DeFi, NFT, AI tokens |
| FUD & FOMO | Fear и greed drivers |
| TradFi vs DeFi | Сравнение традфи и крипты |
| Gas Fees | ETH gas pain |

### 4. Добавлены крипто-персоналии

- **Michael Saylor** — Bitcoin максималист, laser eyes
- **Larry Fink / BlackRock** — институциональное принятие, ETF
- **Vitalik Buterin** — Ethereum, gas fees

### 5. Добавлены иконичные крипто-мемы

- **Bogdanoff "Dump It"** — манипуляция рынком
- **Laser Eyes** — Bitcoin bull символ
- **HFSP** — Have Fun Staying Poor
- **NGU** — Number Go Up
- **WAGMI/NGMI** — CT культура

### 6. Добавлен CT сленг

GM, WAGMI, NGMI, GG, Ser, Wen, LFG, NFA, DYOR, Probably Nothing, Few Understand, HFSP, NGU

### 7. Обновлён templates.json до v2.0

**Добавлены новые поля для каждого шаблона:**
- `sentiment` — настроение рынка
- `emotions` — эмоции мема
- `humor_type` — тип юмора
- `crypto_tags` — крипто-теги
- `best_for` — когда использовать
- `crypto_examples` — примеры для крипто

**Добавлены новые шаблоны:**
- Clown Applying Makeup (copium progression)
- Panik Kalm Panik (volatility)
- Surprised Pikachu (obvious outcomes)
- Gigachad (diamond hands energy)
- Skeleton Waiting (eternal copium)
- Drowning High Five (buying dips)

### 8. Итоговый MVP список — 20 шаблонов

| Приоритет | Шаблоны |
|-----------|---------|
| ⭐⭐⭐ | Drake, Distracted BF, Stonks, Not Stonks, This Is Fine, Clown Makeup, Wojak Mask, Bogdanoff |
| ⭐⭐ | Expanding Brain, Always Has Been, Sad Pablo, Woman vs Cat, Gru's Plan, Panik Kalm, Gigachad |
| ⭐ | Surprised Pikachu, Skeleton Waiting, Drowning High Five |

---

## Файлы созданы/обновлены

```
brainstorm/
├── meme-categories-crypto.md   # Полная таксономия (v2.0)
├── meme-knowledge-base.md      # План базы знаний
├── project-roadmap.md          # Роадмап проекта
└── what-has-been-done.md       # Этот файл

data/meme_templates/
├── templates.json              # Обновлён до v2.0 с крипто-полями
├── drake.jpg                   # ✓ Загружен
└── distracted-boyfriend.jpg    # ✓ Загружен
```

---

## Следующие шаги

### Приоритет 1: База данных шаблонов
1. ✅ Спарсить 100 мемов с Imgflip (сделано)
2. ⏳ Vision анализ: пройтись по 100 картинкам, сгенерировать `ai_context` и `tags`
3. ⏳ Написать seed скрипт для загрузки templates.json → Neon БД

### Приоритет 2: Крипто-контекст
4. Добавить `crypto_examples` для топ-20 шаблонов
5. Интегрировать CT сленг в промпты AI
6. Добавить Bogdanoff шаблон (приоритетный крипто-мем)

### Приоритет 3: Фронтенд
7. Создать UI в Lovable
8. Экспортировать в GitHub
9. Подключить к Flask API

### Приоритет 4: Тестирование
10. Тестировать генерацию мемов через API
11. Проверить качество LLM-генерации текста
