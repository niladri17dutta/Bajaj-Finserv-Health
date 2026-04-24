# 🏆 Quiz Leaderboard System — Bajaj Finserv Internship Assignment

> **Challenge Type**: Quiz Leaderboard System — Internship
Assignment
> **Registration Number**: `RA2311003010278`
> **Language**: Python 3
> **Submission**: Single POST to `/quiz/submit` after 10 polls

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Core Challenge — Deduplication](#-core-challenge--deduplication)
- [Expected Flow](#-expected-flow)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Usage](#-usage)
- [Configuration](#-configuration)
- [API Reference](#-api-reference)
- [Sample Output](#-sample-output)
- [Edge Cases Handled](#-edge-cases-handled)
- [Requirements Checklist](#-requirements-checklist)
- [Author](#-author)

---

## 🔍 Overview

This project is a solution to the **Bajaj Finserv Internship Assignment — Quiz Leaderboard System**, a real-world backend integration problem. The challenge simulates a distributed system where a quiz validator API streams score events across multiple polls. Due to the nature of distributed systems, **the same event data can appear in more than one poll response**.

The goal is to:
- Correctly **deduplicate** events using a composite key
- **Aggregate** participant scores without double-counting
- **Rank** participants by total score
- **Submit** one clean, accurate leaderboard to the validator

---

## 📋 Problem Statement

A quiz show has multiple participants earning scores across several rounds. An external validator API serves these results across **10 sequential poll calls**. The same event data (same round + same participant) **may appear in more than one poll**, simulating real-world at-least-once delivery guarantees common in distributed systems.

Your task is to:
1. Poll the API exactly **10 times** (poll index `0` through `9`)
2. Maintain a **mandatory 5-second delay** between each poll
3. **Deduplicate** events using the composite key `(roundId + participant)`
4. **Aggregate** scores per participant
5. **Sort** participants by `totalScore` in descending order
6. **Compute** the combined total score across all participants
7. **Submit** the leaderboard exactly **once**

---

## ⚠️ Core Challenge — Deduplication

The central difficulty of this problem is correctly handling **duplicate API response data**. If duplicates are not filtered, the total score will be inflated and the submission will fail validation.

### ❌ Incorrect Approach (No Deduplication)

| Poll | Event               | Action       | Alice's Total |
|------|---------------------|--------------|---------------|
| 1    | Alice, R1, score=10 | Add +10      | 10            |
| 3    | Alice, R1, score=10 | Add +10 again| **20** ❌     |

### ✅ Correct Approach (With Deduplication)

| Poll | Event               | Action                   | Alice's Total |
|------|---------------------|--------------------------|---------------|
| 1    | Alice, R1, score=10 | Add +10                  | 10            |
| 3    | Alice, R1, score=10 | **Duplicate → Ignore** ✅ | **10** ✅     |

The deduplication key is: `(roundId, participant)` — if this pair has already been seen, skip the event entirely.

---

## 🔄 Expected Flow

```
┌─────────────────────────────────────────────────┐
│         START: Poll Index = 0                   │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
        ┌────────────────────────┐
        │  GET /quiz/messages    │
        │  ?regNo=...&poll=N     │
        └────────────┬───────────┘
                     │
                     ▼
        ┌────────────────────────┐
        │  For each event:       │
        │  Check (roundId,       │
        │  participant) in seen? │
        └────────────┬───────────┘
                     │
          ┌──────────┴──────────┐
          │ YES (Duplicate)     │ NO (New Event)
          ▼                     ▼
       [Skip]           scores[participant]
                             += score
                     │
                     ▼
        ┌────────────────────────┐
        │  poll < 9?             │
        │  Wait 5 seconds        │
        │  Increment poll index  │
        └────────────┬───────────┘
                     │
                     ▼ (After all 10 polls)
        ┌────────────────────────┐
        │  Sort leaderboard by   │
        │  totalScore DESC       │
        └────────────┬───────────┘
                     │
                     ▼
        ┌────────────────────────┐
        │  POST /quiz/submit     │
        │  { regNo, leaderboard }│
        └────────────┬───────────┘
                     │
                     ▼
        ┌────────────────────────┐
        │  Print server response │
        │  { isCorrect, total.. }│
        └────────────────────────┘
```

---

## 📁 Project Structure

```
Bajaj Finserv/
│
├── solution.py        # Main solution script — polls, deduplicates, submits
└── README.md          # Project documentation (this file)
```

---

## ✅ Prerequisites

| Requirement | Version  | Purpose                         |
|-------------|----------|---------------------------------|
| Python      | 3.7+     | Runtime                         |
| pip         | Latest   | Package manager                 |
| `requests`  | Any      | HTTP client for API calls       |

---

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/niladri17dutta/Bajaj-Finserv-Health.git
cd Bajaj-Finserv-Health
```

### 2. (Optional) Create a Virtual Environment

```bash
python -m venv venv

# Activate — Windows
venv\Scripts\activate

# Activate — macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install requests
```

---

## ▶️ Usage

```bash
python solution.py
```

The script runs fully autonomously:

| Step | What Happens                                         | Duration        |
|------|------------------------------------------------------|-----------------|
| 1–10 | Polls `/quiz/messages` with `poll=0` through `poll=9`| ~45s (5s delay) |
| 11   | Sorts leaderboard, submits to `/quiz/submit`         | Instant         |
| 12   | Prints the server's JSON validation response         | Instant         |

> **⚠️ Important**: Do NOT terminate the script early. The mandatory 5-second inter-poll delay is a hard requirement. The full run takes approximately **45–50 seconds**.

---

## 🔧 Configuration

Modify these constants in `solution.py` to adjust behaviour:

| Constant     | Default           | Description                                            |
|--------------|-------------------|--------------------------------------------------------|
| `REG_NO`     | `RA2311003010278` | Your unique registration number                        |
| `POLL_COUNT` | `10`              | Number of polls — **must be 10** per requirements      |
| `POLL_DELAY` | `5`               | Seconds between polls — **must be ≥5** per requirements|

---

## 🌐 API Reference

### `GET /quiz/messages` — Fetch Quiz Events

Retrieves a batch of scored quiz events for a given poll index.

**Endpoint:**
```
GET https://devapigw.vidalhealthtpa.com/srm-quiz-task/quiz/messages
```

**Query Parameters:**

| Parameter | Type    | Required | Description                                |
|-----------|---------|----------|--------------------------------------------|
| `regNo`   | string  | ✅ Yes   | Your unique registration number            |
| `poll`    | integer | ✅ Yes   | Poll index — must be `0` through `9`       |

**Example Request:**
```
GET /quiz/messages?regNo=RA2311003010278&poll=0
```

**Response Schema:**
```json
{
  "regNo": "RA2311003010278",
  "setId": "SET_1",
  "pollIndex": 0,
  "events": [
    { "roundId": "R1", "participant": "Alice", "score": 10 },
    { "roundId": "R1", "participant": "Bob",   "score": 20 }
  ]
}
```

> **Note**: The same event `(roundId + participant)` may appear in multiple poll responses. This is by design — your code must handle it.

---

### `POST /quiz/submit` — Submit Final Leaderboard

Submits the aggregated, deduplicated, and sorted leaderboard to the validator.

**Endpoint:**
```
POST https://devapigw.vidalhealthtpa.com/srm-quiz-task/quiz/submit
```

**Request Body:**
```json
{
  "regNo": "RA2311003010278",
  "leaderboard": [
    { "participant": "Bob",   "totalScore": 120 },
    { "participant": "Alice", "totalScore": 100 }
  ]
}
```

**Response Schema:**
```json
{
  "isCorrect": true,
  "isIdempotent": true,
  "submittedTotal": 220,
  "expectedTotal": 220,
  "message": "Correct!"
}
```

| Field            | Type    | Description                                              |
|------------------|---------|----------------------------------------------------------|
| `isCorrect`      | boolean | `true` if your leaderboard matches the expected answer   |
| `isIdempotent`   | boolean | `true` if the submission is a valid idempotent operation |
| `submittedTotal` | integer | Sum of all `totalScore` values you submitted             |
| `expectedTotal`  | integer | The correct expected total score                         |
| `message`        | string  | Human-readable validation message                        |

---

## 📊 Sample Output

A successful run looks like:

```
[Poll 0] Fetching events...
[Poll 1] Fetching events... (waiting 5s)
...
[Poll 9] Fetching events...

Submitting leaderboard...

{
  "isCorrect": true,
  "isIdempotent": true,
  "submittedTotal": 350,
  "expectedTotal": 350,
  "message": "Correct!"
}
```

*(Exact scores depend on the live server state at submission time.)*

---

## 🛡️ Edge Cases Handled

| Scenario                                      | Handling Strategy                                                     |
|-----------------------------------------------|-----------------------------------------------------------------------|
| Duplicate events across multiple polls        | `seen_events` set with `(roundId, participant)` composite key         |
| HTTP 4xx / 5xx errors                         | `response.raise_for_status()` raises `HTTPError` immediately          |
| Network timeouts                              | `timeout=15` on every `GET` and `POST` request                        |
| Missing `events` key in response              | `data.get("events", [])` safely returns an empty list                 |
| Non-ASCII participant names on Windows        | `sys.stdout.reconfigure(encoding="utf-8")` fixes encoding issues      |
| Unnecessary sleep after final poll            | `if poll < POLL_COUNT - 1` skips delay after the last poll            |
| Submitting more than once                     | Single `POST` call placed outside the polling loop — submitted once   |

---

## ✔️ Requirements Checklist

| Requirement                                           | Status |
|-------------------------------------------------------|--------|
| Poll API exactly 10 times (poll=0 through poll=9)     | ✅     |
| Mandatory 5-second delay between each poll            | ✅     |
| Deduplicate events using `(roundId + participant)` key| ✅     |
| Aggregate scores correctly per participant            | ✅     |
| Leaderboard sorted by `totalScore` descending         | ✅     |
| Total score computed correctly (no inflation)         | ✅     |
| Submit leaderboard exactly once                       | ✅     |

---

## 👨‍💻 Author

| Field               | Value                                                          |
|---------------------|----------------------------------------------------------------|
| **Name**            | Niladri Dutta                                                  |
| **Registration No** | RA2311003010278                                                |
| **Challenge**       | Bajaj Finserv — Quiz Leaderboard System (Internship Assignment)|
| **GitHub**          | [niladri17dutta](https://github.com/niladri17dutta)            |

