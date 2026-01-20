# Meme Knowledge Base — База знаний мемов

## Проблема

AI знает мемы только до даты обучения. Новые мемы появляются каждый день.

## Решение

Создать самообучающуюся базу знаний мемов с RAG (Retrieval Augmented Generation).

---

## TODO

### Фаза 1: Базовая структура
- [ ] Создать модель `MemeKnowledge` в БД
- [ ] Создать сервис `MemeAnalyzer` — анализ структуры мема по картинке
- [ ] Создать API endpoint для добавления новых мемов
- [ ] Админка/CLI для добавления мемов вручную

### Фаза 2: Анализ юмора
- [ ] Определение типа юмора (сравнение, ирония, абсурд, сарказм)
- [ ] Определение эмоции мема
- [ ] Определение структуры шутки (setup → punchline, bad vs good, etc.)
- [ ] Анализ успешных примеров (что залетело и почему)

### Фаза 3: Векторный поиск
- [ ] Интеграция ChromaDB или Pinecone
- [ ] Image embeddings (CLIP или аналог)
- [ ] Text embeddings для описаний и примеров
- [ ] Поиск похожих мемов по теме/эмоции

### Фаза 4: Автоматическое обучение
- [ ] Парсинг виральных твитов с мемами
- [ ] Автоматическое добавление новых мемов в базу
- [ ] Анализ что залетает, обновление "virality score"

---

## Архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                    MEME KNOWLEDGE BASE                       │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐     │
│  │   Юзер      │    │   Парсер    │    │   Админ     │     │
│  │  добавляет  │    │  Twitter/X  │    │   вручную   │     │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘     │
│         │                  │                  │             │
│         └──────────────────┼──────────────────┘             │
│                            ▼                                 │
│                   ┌─────────────────┐                       │
│                   │  MemeAnalyzer   │                       │
│                   │  (AI анализ)    │                       │
│                   └────────┬────────┘                       │
│                            │                                 │
│         ┌──────────────────┼──────────────────┐             │
│         ▼                  ▼                  ▼             │
│  ┌─────────────┐   ┌─────────────┐   ┌─────────────┐       │
│  │  PostgreSQL │   │  ChromaDB   │   │   Files     │       │
│  │  (метадата) │   │  (vectors)  │   │  (images)   │       │
│  └─────────────┘   └─────────────┘   └─────────────┘       │
│                                                              │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      ИСПОЛЬЗОВАНИЕ                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Запрос: "Сделай мем про крипту, саркастичный"              │
│                            │                                 │
│                            ▼                                 │
│  1. Поиск по векторам: тема=финансы, эмоция=сарказм         │
│  2. Находим: Stonks, Not Stonks, Sad Pablo, новый_мем_2024  │
│  3. Ранжируем по virality_score                              │
│  4. Предлагаем топ-3 с примерами текстов                    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Структура данных

### MemeKnowledge (PostgreSQL)

```python
class MemeKnowledge:
    id: int
    slug: str                    # "drake", "stonks"
    name: str                    # "Drake Hotline Bling"
    image_path: str              # путь к картинке

    # Визуальная структура
    panels_count: int            # количество панелей
    text_zones: JSON             # зоны для текста
    has_characters: bool         # есть ли персонажи

    # Паттерн юмора
    humor_type: str              # comparison, reaction, label, progression
    emotion: str                 # sarcastic, wholesome, sad, absurd
    joke_structure: str          # bad_vs_good, setup_punchline, escalation

    # Контекст использования
    topics: JSON                 # ["crypto", "work", "relationships"]
    best_for: JSON               # ["hot takes", "unpopular opinions"]

    # Метрики
    virality_score: float        # средний успех мемов с этим шаблоном
    times_used: int              # сколько раз использовали

    # Timestamps
    created_at: datetime
    last_viral_at: datetime      # когда последний раз залетел
```

### ViralExample (PostgreSQL)

```python
class ViralExample:
    id: int
    meme_id: int                 # FK to MemeKnowledge

    texts: JSON                  # {"top": "...", "bottom": "..."}
    source_url: str              # ссылка на оригинал
    source_platform: str         # twitter, reddit, etc.

    likes: int
    retweets: int
    comments: int

    posted_at: datetime
    topic_tags: JSON             # ["crypto", "bitcoin"]
```

### MemeEmbedding (ChromaDB)

```python
{
    "id": "drake",
    "image_embedding": [0.1, 0.2, ...],      # CLIP embedding картинки
    "description_embedding": [0.3, 0.4, ...], # text embedding описания
    "metadata": {
        "humor_type": "comparison",
        "emotion": "sarcastic",
        "topics": ["choices", "preferences"]
    }
}
```

---

## API Endpoints (новые)

```
POST /api/v1/memes/knowledge/add
  - Добавить новый мем в базу знаний
  - Input: image, name, examples[]
  - AI анализирует и заполняет остальное

GET /api/v1/memes/knowledge/search
  - Поиск мемов по теме/эмоции
  - Input: topic, emotion, humor_type
  - Output: список подходящих мемов

POST /api/v1/memes/knowledge/analyze
  - Проанализировать картинку мема
  - Input: image
  - Output: структура, предполагаемый тип юмора

GET /api/v1/memes/knowledge/{slug}/examples
  - Получить виральные примеры мема
  - Output: топ примеров с метриками
```

---

## Файловая структура

```
backend/
├── app/
│   ├── models/
│   │   └── meme_knowledge.py      # Модели БД
│   └── services/
│       └── meme_knowledge/
│           ├── __init__.py
│           ├── analyzer.py        # AI анализ мема
│           ├── embeddings.py      # Работа с векторами
│           ├── matcher.py         # Поиск похожих
│           └── viral_tracker.py   # Отслеживание успеха
│
└── data/
    └── meme_knowledge/
        ├── images/                # Картинки мемов
        └── chroma/                # Векторная БД
```

---

## Приоритет реализации

1. **Сейчас**: Базовый генератор работает с ручными шаблонами ✅
2. **Следующий шаг**: MemeAnalyzer — добавляешь картинку, AI определяет зоны текста
3. **Потом**: Векторный поиск — умный подбор шаблона под тему
4. **Финал**: Авто-обучение из Twitter — база растёт сама

---

## Заметки

- Для image embeddings можно использовать OpenAI CLIP или Google Vision
- ChromaDB — бесплатная локальная векторная БД, хороша для старта
- Потом можно мигрировать на Pinecone для продакшена
